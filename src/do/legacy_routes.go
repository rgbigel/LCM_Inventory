/*
================================================================================
FILE NAME      : legacy_routes.go
PACKAGE        : main
DESCRIPTION    : Routes the pages still call from the legacy PowerShell daemon (BUG-348 item 1, CRP-358):
                 /set_priority, /query_all_short_names, /print, /abort, served through the governed tools
                 and the tables (no JSON store), plus the registry of running synchronous executions.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-09
LAST MODIFIED  : 2026-12-09
VERSION        : 10.2.11
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-09 - 10.2.11: CRP-358 closing part (BUG-348 item 1, operator decision 2026-11-19): the four routes
                      of the legacy daemon (tools/LcmDesktopDaemon.ps1) ported; priority changes run the
                      governed lifecycle tool and the short-name map is built from the tools.db export, both
                      with the explorer token (CRP-343: no elevation for ledger or catalog work).
================================================================================
*/

package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os/exec"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"
)

// ---------------------------------------------------------------------------------------------- run registry

// activeRuns holds the synchronous executions that POST /abort may end (pid -> description).
var (
	activeRunsLock sync.Mutex
	activeRuns     = map[int]string{}
)

// registerRun records a running process; the returned function removes it again.
func registerRun(pid int, description string) func() {
	activeRunsLock.Lock()
	activeRuns[pid] = description
	activeRunsLock.Unlock()
	return func() {
		activeRunsLock.Lock()
		delete(activeRuns, pid)
		activeRunsLock.Unlock()
	}
}

// abortRuns ends every registered process with its child processes (taskkill /T /F, like the legacy
// daemon's Kill($true)) and returns the ended and the failed process IDs.
func abortRuns() ([]int, map[int]string) {
	activeRunsLock.Lock()
	pids := make([]int, 0, len(activeRuns))
	for pid := range activeRuns {
		pids = append(pids, pid)
	}
	activeRunsLock.Unlock()
	sort.Ints(pids)

	ended := make([]int, 0, len(pids))
	failed := map[int]string{}
	for _, pid := range pids {
		ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
		out, err := exec.CommandContext(ctx, "taskkill.exe", "/T", "/F", "/PID", strconv.Itoa(pid)).CombinedOutput()
		cancel()
		if err != nil {
			failed[pid] = strings.TrimSpace(fmt.Sprintf("%v: %s", err, out))
			continue
		}
		ended = append(ended, pid)
	}
	return ended, failed
}

// ------------------------------------------------------------------------------------------------- helpers

// runGovernedTool runs a PowerShell command with the explorer token (non-elevated, CRP-343) and captures it.
func runGovernedTool(command string, timeout time.Duration) (int, string, string, error) {
	gitRoot := GetGitRoot()
	program := "pwsh.exe"
	if p, err := exec.LookPath(program); err == nil {
		program = p
	}
	args := []string{"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", command}
	return startUnelevated(program, args, gitRoot, createNoWindow, true, timeout)
}

func psQuote(s string) string {
	return "'" + strings.ReplaceAll(s, "'", "''") + "'"
}

// actionLogSink records the legacy routes; replaced in tests to keep the live log untouched (like denyLogger).
var actionLogSink = recordActionLog

func logRoute(r *http.Request, command string, code int, status string, stdout string, stderr string, start time.Time) {
	actionLogSink(ActionLog{
		Timestamp:  time.Now().Format("2006-01-02 15:04:05"),
		Command:    command,
		ExitCode:   code,
		DurationMs: time.Since(start).Milliseconds(),
		Status:     status,
		Elevated:   false,
		Stdout:     stdout,
		Stderr:     stderr,
		Path:       routeDaemon,
		Caller:     daemonCaller(r),
		Decision:   "legacy route (CRP-358): explorer token",
	})
}

// --------------------------------------------------------------------------------------------------- routes

// handleSetPriority serves POST /set_priority {id, priority}: the governed lifecycle tool writes the ledger.
func handleSetPriority(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	body, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}
	var req struct {
		ID       json.Number `json:"id"`
		Priority json.Number `json:"priority"`
	}
	if err := json.Unmarshal(body, &req); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Invalid JSON body"})
		return
	}
	id, errID := req.ID.Int64()
	prio, errPrio := req.Priority.Int64()
	if errID != nil || errPrio != nil || id <= 0 || prio < 0 || prio > 10 {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "id must be a positive number and priority 0..10"})
		return
	}

	start := time.Now()
	tool := filepath.Join(GetGitRoot(), "LCM_Inventory", "tools", "Invoke-ProposalAction.ps1")
	command := fmt.Sprintf("& %s -Action priority -TargetExpression %d -Priority %d", psQuote(tool), id, prio)
	code, stdout, stderr, err := runGovernedTool(command, 60*time.Second)
	if err != nil {
		logRoute(r, command, 1, "ERROR", "", err.Error(), start)
		writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "priority tool not started: " + err.Error()})
		return
	}
	status := "COMPLETED"
	if code != 0 {
		status = "ERROR"
	}
	logRoute(r, command, code, status, stdout, stderr, start)
	if code != 0 {
		httpCode := http.StatusInternalServerError
		if strings.Contains(strings.ToLower(stdout+stderr), "not found") {
			httpCode = http.StatusNotFound
		}
		writeJSON(w, httpCode, map[string]interface{}{"error": strings.TrimSpace(stderr), "exitCode": code})
		return
	}
	writeJSON(w, http.StatusOK, map[string]interface{}{"status": "OK", "id": id, "priority": prio})
}

// handleQueryAllShortNames serves POST|GET /query_all_short_names and /short_names_map:
// {status, map: {tool name: [short name, aliases...]}} from the tools.db export (LcmToolCatalog.psm1).
func handleQueryAllShortNames(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost && r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	start := time.Now()
	module := filepath.Join(GetGitRoot(), "LCM_Inventory", "modules", "LcmToolCatalog.psm1")
	command := fmt.Sprintf("Import-Module -Name %s; Get-LcmToolStoreDocument -Store catalog -AsJson", psQuote(module))
	code, stdout, stderr, err := runGovernedTool(command, 60*time.Second)
	if err != nil || code != 0 {
		msg := strings.TrimSpace(stderr)
		if err != nil {
			msg = err.Error()
		}
		logRoute(r, command, 1, "ERROR", "", msg, start)
		writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "catalog export failed: " + msg})
		return
	}
	shortNames, errMap := buildShortNameMap(stdout)
	if errMap != nil {
		logRoute(r, command, 1, "ERROR", "", errMap.Error(), start)
		writeJSON(w, http.StatusInternalServerError, map[string]string{"error": errMap.Error()})
		return
	}
	logRoute(r, command, 0, "COMPLETED", fmt.Sprintf("%d tools", len(shortNames)), "", start)
	writeJSON(w, http.StatusOK, map[string]interface{}{"status": "OK", "map": shortNames})
}

// buildShortNameMap turns the catalog export into tool name -> short name plus aliases (legacy shape).
func buildShortNameMap(export string) (map[string][]string, error) {
	text := strings.TrimSpace(export)
	if i := strings.Index(text, "["); i > 0 {
		text = text[i:]
	}
	var entries []struct {
		Name      string          `json:"Name"`
		ShortName string          `json:"ShortName"`
		Aliases   json.RawMessage `json:"Aliases"`
	}
	if err := json.Unmarshal([]byte(text), &entries); err != nil {
		return nil, fmt.Errorf("catalog export is not a JSON array: %w", err)
	}
	result := make(map[string][]string, len(entries))
	for i := range entries {
		name := strings.TrimSpace(entries[i].Name)
		if name == "" {
			continue
		}
		names := result[name]
		if names == nil {
			names = make([]string, 0)
		}
		candidates := []string{entries[i].ShortName}
		var list []string
		var single string
		if err := json.Unmarshal(entries[i].Aliases, &list); err == nil {
			candidates = append(candidates, list...)
		} else if err := json.Unmarshal(entries[i].Aliases, &single); err == nil {
			candidates = append(candidates, single)
		}
		for _, c := range candidates {
			c = strings.TrimSpace(c)
			if c == "" {
				continue
			}
			known := false
			for _, n := range names {
				if n == c {
					known = true
					break
				}
			}
			if !known {
				names = append(names, c)
			}
		}
		result[name] = names
	}
	return result, nil
}

// handlePrint serves POST /print and /export_pdf: the table print atom notifies the daemon; logged only.
func handlePrint(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	body, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}
	req := struct {
		DocumentTitle string `json:"documentTitle"`
		Subsystem     string `json:"subsystem"`
		ViewMode      string `json:"viewMode"`
		Action        string `json:"action"`
	}{}
	if len(strings.TrimSpace(string(body))) > 0 {
		if err := json.Unmarshal(body, &req); err != nil {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Invalid JSON body"})
			return
		}
	}
	if req.DocumentTitle == "" {
		req.DocumentTitle = "LCM Display Table"
	}
	if req.Action == "" {
		req.Action = "preview"
	}
	if req.Subsystem == "" {
		req.Subsystem = "LCM"
	}
	if req.ViewMode == "" {
		req.ViewMode = "Default"
	}
	start := time.Now()
	logRoute(r, fmt.Sprintf("print: title=%q subsystem=%q mode=%q action=%q", req.DocumentTitle, req.Subsystem, req.ViewMode, req.Action), 0, "COMPLETED", "", "", start)
	writeJSON(w, http.StatusOK, map[string]interface{}{
		"status":    "OK",
		"timestamp": time.Now().Format("2006-01-02 15:04:05"),
		"action":    req.Action,
		"title":     req.DocumentTitle,
		"subsystem": req.Subsystem,
	})
}

// handleAbort serves POST /abort and /abort_execution: ends the running synchronous executions.
func handleAbort(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	start := time.Now()
	ended, failed := abortRuns()
	if len(ended) == 0 && len(failed) == 0 {
		writeJSON(w, http.StatusOK, map[string]interface{}{"status": "IDLE", "message": "No active execution process to abort.", "success": true})
		return
	}
	status := "ABORTED"
	if len(failed) > 0 {
		status = "ERROR"
	}
	logRoute(r, fmt.Sprintf("abort: ended %v, failed %v", ended, failed), 0, status, "", "", start)
	writeJSON(w, http.StatusOK, map[string]interface{}{"status": status, "pids": ended, "failed": failed, "success": len(failed) == 0})
}
