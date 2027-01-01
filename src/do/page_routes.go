/*
================================================================================
FILE NAME      : page_routes.go
PACKAGE        : main
DESCRIPTION    : Routes the pages still call from the legacy PowerShell daemon (BUG-348 item 1, CRP-358):
                 /set_priority, /query_all_short_names, /print, /abort, /sync_json (BUG-429), served through
                 the governed tools and the tables, plus the registry of running synchronous executions.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-09 00:00:00
LAST MODIFIED  : 2027-01-01 09:46:28
VERSION        : 11.0.1
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-09 - 10.2.11: CRP-358 closing part (BUG-348 item 1, operator decision 2026-11-19): the four routes
                      of the legacy daemon (tools/LcmDesktopDaemon.ps1) ported; priority changes run the
                      governed lifecycle tool and the short-name map is built from the tools.db export, both
                      with the explorer token (CRP-343: no elevation for ledger or catalog work).
2026-12-22 - 10.2.12: BUG-429 POST /sync_json, /sync_overrides: the Tool Explorer edits (allowed fields, Admin
                      level 0..3) are merged field by field into config/tool_catalog_overrides.json (atomic
                      write; entries and fields not edited stay) and the catalog build (Update-ToolCatalog.ps1)
                      runs with the explorer token; status OK only when both succeeded. The overrides file is
                      the catalog source that wins over the stored tools.db row (Implementation 3.19.2), so an
                      edit survives later builds. /rename, /archive, /cleanup, /query_cleanup,
                      /delete_short_name, /add_explorer_option answer 501 (not implemented, nothing changed).
2027-01-01 - 11.0.1: CRP-529 those routes run tools/lcm_tool_actions.py (explorer token); the 501 answers are
                      gone.
================================================================================
*/

package main

import (
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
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

// ------------------------------------------------------------------------------ tool catalog edits (BUG-429)

// overrideFields are the catalog fields a Tool Explorer edit may set; Update-ToolCatalog.ps1 reads them from
// config/tool_catalog_overrides.json.
var overrideFields = map[string]bool{
	"ShortName": true, "Aliases": true, "Audience": true, "Role": true, "Category": true, "Description": true,
	"Example": true, "Group": true, "Domain": true, "Subsystem": true, "SubSystem": true, "Admin": true, "NoExit": true,
}

// toolActionRoutes maps the Tool Explorer routes to the actions of tools/lcm_tool_actions.py (CRP-529).
var toolActionRoutes = map[string]string{"/rename": "rename", "/archive": "archive", "/cleanup": "cleanup",
	"/query_cleanup": "query_cleanup", "/delete_short_name": "delete_short_name", "/add_explorer_option": "add_option"}

// validateOverrides checks an edit set: at least one tool, known fields only, Admin an integer level 0..3.
func validateOverrides(edits map[string]map[string]interface{}) error {
	if len(edits) == 0 {
		return fmt.Errorf("no tool edits in the request")
	}
	for key, fields := range edits {
		if strings.TrimSpace(key) == "" {
			return fmt.Errorf("empty tool key")
		}
		if len(fields) == 0 {
			return fmt.Errorf("tool %s: no fields", key)
		}
		for name, value := range fields {
			if !overrideFields[name] {
				return fmt.Errorf("tool %s: field %s cannot be edited", key, name)
			}
			if name == "Admin" {
				n, ok := value.(float64)
				if !ok || n != float64(int(n)) || n < 0 || n > 3 {
					return fmt.Errorf("tool %s: Admin must be 0 (no) or 1 (yes)", key)
				}
			}
		}
	}
	return nil
}

// mergeOverrides sets every edited field on the stored entry of its tool; entries and fields not edited stay.
func mergeOverrides(stored map[string]map[string]interface{}, edits map[string]map[string]interface{}) {
	for key, fields := range edits {
		entry := stored[key]
		if entry == nil {
			entry = map[string]interface{}{}
			stored[key] = entry
		}
		for name, value := range fields {
			entry[name] = value
		}
	}
}

// writeOverridesFile merges the edits into the overrides file (temporary file, then rename).
func writeOverridesFile(path string, edits map[string]map[string]interface{}) error {
	stored := map[string]map[string]interface{}{}
	data, err := os.ReadFile(path)
	if err == nil {
		if err := json.Unmarshal(data, &stored); err != nil {
			return fmt.Errorf("overrides file unreadable: %w", err)
		}
	} else if !os.IsNotExist(err) {
		return fmt.Errorf("overrides file: %w", err)
	}
	mergeOverrides(stored, edits)
	var buf strings.Builder
	enc := json.NewEncoder(&buf)
	enc.SetEscapeHTML(false)
	enc.SetIndent("", "  ")
	if err := enc.Encode(stored); err != nil {
		return fmt.Errorf("overrides encoding: %w", err)
	}
	tmp := path + ".tmp"
	if err := os.WriteFile(tmp, []byte(buf.String()), 0o644); err != nil {
		return fmt.Errorf("overrides write: %w", err)
	}
	if err := os.Rename(tmp, path); err != nil {
		return fmt.Errorf("overrides replace: %w", err)
	}
	return nil
}

// handleSyncOverrides serves POST /sync_json and /sync_overrides {overrides: {<tool key>: {<field>: value}}}:
// the edits go into config/tool_catalog_overrides.json, then the catalog build writes tools.db and the trampolines.
func handleSyncOverrides(w http.ResponseWriter, r *http.Request) {
	start := time.Now()
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	body, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"status": "ERROR", "error": "Failed reading body"})
		return
	}
	var req struct {
		Overrides map[string]map[string]interface{} `json:"overrides"`
	}
	if err := json.Unmarshal(body, &req); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"status": "ERROR", "error": "Invalid JSON body: " + err.Error()})
		return
	}
	if err := validateOverrides(req.Overrides); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"status": "ERROR", "error": err.Error() + "; nothing was changed"})
		return
	}
	gitRoot := GetGitRoot()
	path := filepath.Join(gitRoot, "LCM_Inventory", "config", "tool_catalog_overrides.json")
	if err := writeOverridesFile(path, req.Overrides); err != nil {
		logRoute(r, "sync_json (overrides file)", 1, "ERROR", "", err.Error(), start)
		writeJSON(w, http.StatusInternalServerError, map[string]string{"status": "ERROR", "error": err.Error() + "; nothing was changed"})
		return
	}
	command := "& " + psQuote(filepath.Join(gitRoot, "LCM_Inventory", "tools", "Update-ToolCatalog.ps1")) + " -Silent"
	code, stdout, stderr, runErr := runGovernedTool(command, 10*time.Minute)
	if runErr != nil || code != 0 {
		reason := strings.TrimSpace(stderr)
		if runErr != nil {
			reason = runErr.Error() + " " + reason
		}
		logRoute(r, "sync_json -> Update-ToolCatalog.ps1", code, "ERROR", stdout, stderr, start)
		writeJSON(w, http.StatusInternalServerError, map[string]interface{}{"status": "ERROR", "overridesWritten": true,
			"error": "the overrides file was written, but the catalog build failed (tools.db unchanged): " + reason})
		return
	}
	logRoute(r, "sync_json -> Update-ToolCatalog.ps1", 0, "COMPLETED", stdout, stderr, start)
	writeJSON(w, http.StatusOK, map[string]interface{}{"status": "OK", "tools": len(req.Overrides),
		"store": "LCM_Inventory/config/tool_catalog_overrides.json, LCM_Inventory/data/tools/tools.db"})
}

// toolActionRunner runs the action tool on a request file; replaced in tests.
var toolActionRunner = func(action string, requestFile string) (int, string, string, error) {
	inventory := filepath.Join(GetGitRoot(), "LCM_Inventory")
	command := "Import-Module -Name " + psQuote(filepath.Join(inventory, "modules", "LcmRuntimeAtoms.psm1")) +
		"; & (Get-LcmRuntimePath -Key 'python') -I " + psQuote(filepath.Join(inventory, "tools", "lcm_tool_actions.py")) +
		" " + action + " --request " + psQuote(requestFile)
	return runGovernedTool(command, 10*time.Minute)
}

// handleToolAction serves a Tool Explorer action: the request body goes to the action tool, whose JSON is the answer.
func handleToolAction(w http.ResponseWriter, r *http.Request) {
	start := time.Now()
	action, known := toolActionRoutes[r.URL.Path]
	if r.Method != http.MethodPost || !known {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	body, err := io.ReadAll(r.Body)
	var request map[string]interface{}
	if err != nil || json.Unmarshal(body, &request) != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"status": "ERROR", "error": "Invalid JSON body; nothing was changed"})
		return
	}
	file, err := os.CreateTemp("", "lcm-tool-action-*.json")
	if err != nil {
		writeJSON(w, http.StatusInternalServerError, map[string]string{"status": "ERROR", "error": err.Error() + "; nothing was changed"})
		return
	}
	defer os.Remove(file.Name())
	_, werr := file.Write(body)
	cerr := file.Close()
	if werr != nil || cerr != nil {
		writeJSON(w, http.StatusInternalServerError, map[string]string{"status": "ERROR", "error": "request file not written; nothing was changed"})
		return
	}
	code, stdout, stderr, runErr := toolActionRunner(action, file.Name())
	var answer map[string]interface{}
	lines := strings.Split(strings.TrimSpace(stdout), "\n")
	if runErr != nil || json.Unmarshal([]byte(lines[len(lines)-1]), &answer) != nil {
		logRoute(r, "lcm_tool_actions.py "+action, code, "ERROR", stdout, stderr, start)
		writeJSON(w, http.StatusInternalServerError, map[string]string{"status": "ERROR", "error": "the action tool gave no answer: " + strings.TrimSpace(stderr)})
		return
	}
	status, result := http.StatusOK, "COMPLETED"
	if code != 0 {
		status, result = http.StatusBadRequest, "ERROR"
	}
	logRoute(r, "lcm_tool_actions.py "+action, code, result, stdout, stderr, start)
	writeJSON(w, status, answer)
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
