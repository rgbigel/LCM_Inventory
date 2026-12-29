/*
================================================================================
FILE NAME      : intentcalls.go
PACKAGE        : main
DESCRIPTION    : Intent call statistics (CRP-410 live test O10): every command run through /execute is
                 queued and recorded in tools.db table tool_intents (call_count, last_called_at,
                 last_duration_ms) through Update-LcmToolIntentCall (LcmToolCatalog.psm1, record-call of
                 sync_tool_catalog_db.py); the daemon has no SQLite driver. Before, only the retired
                 PowerShell daemon recorded calls, so the counters of ShowToolIntents stayed 0.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-18 00:00:00
LAST MODIFIED  : 2026-12-18 00:00:00
VERSION        : 10.2.14
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-18 - 10.2.14: CRP-410 initial (one worker, bounded queue, never blocks the request; a full queue drops
                      the statistic, a failed write is logged in the daemon log only). The local do.exe path
                      (route.go) ends with its process, so it hands its call to the daemon (POST /intent_call,
                      closes the CRP-361 T4 caveat); without a daemon the statistic is skipped.
================================================================================
*/

package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"os/exec"
	"path/filepath"
	"strings"
	"time"
)

// intentCallRequest is the body of POST /intent_call.
type intentCallRequest struct {
	Command    string `json:"command"`
	DurationMs int64  `json:"durationMs"`
}

// handleIntentCall queues a call that a do.exe client ran on its local path.
func handleIntentCall(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	body, err := io.ReadAll(io.LimitReader(r.Body, 64*1024))
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}
	var req intentCallRequest
	if err := json.Unmarshal(body, &req); err != nil || strings.TrimSpace(req.Command) == "" {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Missing or invalid command"})
		return
	}
	queueIntentCall(req.Command, req.DurationMs)
	writeJSON(w, http.StatusAccepted, map[string]string{"status": "QUEUED"})
}

// clientReportIntentCall hands a locally run command to the daemon's statistics queue (best effort, 2 s).
func clientReportIntentCall(command string, durationMs int64) {
	port := GetDaemonPort()
	body, err := json.Marshal(intentCallRequest{Command: command, DurationMs: durationMs})
	if err != nil {
		return
	}
	req, err := http.NewRequest(http.MethodPost, fmt.Sprintf("http://127.0.0.1:%d/intent_call", port), bytes.NewReader(body))
	if err != nil {
		return
	}
	req.Header.Set("Content-Type", "application/json")
	if genuine, _ := daemonIsGenuine(port); genuine {
		if k := readClientKey(); k != "" {
			req.Header.Set(keyHeader, k)
		}
	}
	resp, err := (&http.Client{Timeout: 2 * time.Second}).Do(req)
	if err != nil {
		return
	}
	_ = resp.Body.Close()
}

type intentCall struct {
	command    string
	durationMs int64
	at         time.Time
}

var intentCallQueue = make(chan intentCall, 256)

func init() {
	go intentCallWorker()
}

// queueIntentCall hands one executed command to the statistics worker without waiting.
func queueIntentCall(command string, durationMs int64) {
	clean := strings.TrimSpace(strings.NewReplacer("\r", " ", "\n", " ").Replace(command))
	if clean == "" {
		return
	}
	select {
	case intentCallQueue <- intentCall{command: clean, durationMs: durationMs, at: time.Now()}:
	default:
	}
}

// intentCallCommand builds the PowerShell call; the command text is a single-quoted literal.
func intentCallCommand(gitRoot string, call intentCall) string {
	module := filepath.Join(gitRoot, "LCM_Inventory", "modules", "LcmToolCatalog.psm1")
	quote := func(s string) string { return "'" + strings.ReplaceAll(s, "'", "''") + "'" }
	return fmt.Sprintf("Import-Module -Name %s; Update-LcmToolIntentCall -CommandOrPath %s -DurationMs %d -Timestamp ([datetime]::ParseExact(%s, 'yyyy-MM-dd HH:mm:ss', $null))",
		quote(module), quote(call.command), call.durationMs, quote(call.at.Format("2006-01-02 15:04:05")))
}

func intentCallWorker() {
	for call := range intentCallQueue {
		gitRoot := GetGitRoot()
		pwsh, err := exec.LookPath("pwsh.exe")
		if err != nil {
			log.Printf("intent call statistics: pwsh.exe not found: %v", err)
			continue
		}
		args := []string{"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", intentCallCommand(gitRoot, call)}
		code, stdout, stderr, err := startUnelevated(pwsh, args, gitRoot, createNoWindow, true, 60*time.Second)
		if err != nil || code != 0 {
			log.Printf("intent call statistics for %q failed (exit %d): %v %s", call.command, code, err, strings.TrimSpace(stdout+" "+stderr))
		}
	}
}
