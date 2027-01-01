/*
================================================================================
FILE NAME      : daemon.go
PACKAGE        : main
DESCRIPTION    : HTTP daemon listener for Session 1 desktop execution and telemetry.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-11-11 00:00:00
LAST MODIFIED  : 2026-12-30 18:51:05
VERSION        : 11.0.2
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-11-11 - 10.0.0: Initial implementation.
2026-11-15 - 10.2.2: CRP-335 POST /displays/refresh/<id> re-renders the display (Invoke-LcmDisplayRender.ps1)
                     before reporting its revision; previously it only echoed the artifact timestamp.
2026-11-17 - 10.2.3: BUG-347 every non-GET/HEAD/OPTIONS request passes guardMutations (guard.go):
                     foreign browser origins and non-JSON bodies are refused and logged.
2026-11-17 - 10.2.4: CRP-343 caller key (auth.go) on every state-changing route; /execute runs
                     elevated only for authenticated requests naming an elevated atom of an
                     admin tool (elevation.go); everything else, /open, /open_editor and display
                     rendering run with the explorer token (non-elevated); pages served by the
                     daemon carry the key shim and no Access-Control-Allow-Origin.
2026-11-18 - 10.2.5: CRP-354 /foreground waits up to waitMs and reports whether the window is active.
2026-11-18 - 10.2.6: BUG-356 /displays/status publishedAt is the publication time of the revision (artifact
                     time), not the time of the query; the page badge changes only with the displayed data.
2026-12-01 - 10.2.10: CRP-358 step 5 GET /proposals.json serves the export of proposals.db (launcher
                      lcmproposalstore.cmd, explorer token); proposals.json is no longer read; a failed
                      export answers 500 instead of an empty ledger.
2026-12-24 - 10.2.22: CRP-430 GET /status reports the one version constant (version.go), no literal.
2026-12-22 - 10.2.21: BUG-433 the key shim of daemon pages renews its key after a daemon restart (auth.go).
2026-12-22 - 10.2.20: BUG-429 POST /sync_json and /sync_overrides store the Tool Explorer edits (page_routes.go);
                      the Tool Explorer routes the daemon does not implement answer 501 instead of the status reply.
2026-12-21 - 10.2.19: BUG-421 /execute refuses a request with -elevated whose elevation verdict is non-elevated
                      (status REFUSED, exit code 1, logged) instead of running it non-elevated. An elevated
                      asynchronous start uses startDetached (no null-device stdin), so -noexit consoles stay open.
2026-12-20 - 10.2.18: CRP-414 POST /displays/activate brings an already open display tab to the front through the LCM
                      browser extension (GET /ext/poll long-poll, GET /ext/status; extension.go).
2026-12-19 - 10.2.17: CRP-419 (RULE-DSP-017) the status of a rendered display names its source (render <renderer>),
                      so every display badge shows time and source of its data.
2026-12-19 - 10.2.16: CRP-382 S4 the tool, intents, atoms, home and strategies displays are live (registry);
                      format sources of the registry export count for a format change (registry.go).
2026-12-19 - 10.2.15: CRP-382 the daemon starts and supervises the data service (dataservice.go) and stops it on
                      /stop; GET /data/<view> reads through it. A live display (registry data_views) renders only
                      on a format change (artifact older than renderer or template); its status revision,
                      publishedAt (time of the data) and source come from the service, /displays/data/<id> is
                      the service payload; a data change needs no render.
2026-12-15 - 10.2.14: CRP-410 the standard displays come from the registry (registry.go, export of tools.db table
                      standard_displays): routes, /displays/<kind>/<id>, artifacts (git-root relative) and the
                      render list; no hard-coded display list any more. GET / from a browser (Accept text/html)
                      serves the home page (ShowHome), other clients keep the status JSON. Display and snapshot
                      pages get the Back target of their parent display (lcm-display-nav.js). Live test
                      2026-12-18: every /execute command is queued for the intent call statistics
                      (intentcalls.go), synchronous with its duration, asynchronous with 0.
2026-12-15 - 10.2.13: CRP-363 display identity atoms (ShowAtoms, SHOW_ATOMS.html: /atoms, /show_atoms,
                      /show_atoms.html, /displays/<kind>/atoms); atoms, tool_intents and intents are renderable, so a
                      refresh re-renders them like the other displays (before, tool_intents was only re-read).
2026-12-14 - 10.2.12: BUG-409 asynchronous dispatch runs a first word that resolves to an .exe directly (as the
                      synchronous path does), not only words ending in .exe; a cmd.exe /c|/k fallback gets its
                      command line raw (cmdShellCommandLine): escaping the command as one argument turned its
                      quotes into \" (notepad++ "<file>" reached Notepad++ as "<file>\", a folder).
2026-12-09 - 10.2.11: CRP-358 closing part (BUG-348 item 1): /set_priority, /query_all_short_names, /print
                      and /abort served (page_routes.go); synchronous executions register their process so
                      /abort can end them (own-token path here, explorer-token path in elevation.go).
2026-11-19 - 10.2.8: CRP-361 /execute logs path, caller and decision like the client's local path
                     (one format); execute helpers take ownToken (the daemon passes its elevation decision);
                     /open_editor and /edit removed (T5: external tools start as themselves through /api/action,
                     which now accepts options.windowStyle).
2026-11-19 - 10.2.8: BUG-348 the Access-Control-Allow-Origin wildcard is removed from the display,
                     display-page, asset and snapshot routes (operator: only daemon pages read them).
2026-11-20 - 10.2.9: BUG-380 B13 /api/action honours the options block (sync, elevated, windowStyle, noExit,
                     timeoutMs) also when the command is given at the top level (parseExecuteBody); the
                     ControlHub sync actions ran asynchronously and its refresh read the old ledger.
2026-12-30 18:51:05 - 11.0.2: BUG-502 a synchronous call past its timeout asks the operator instead of being stopped; stop ends the process tree.
================================================================================
*/

package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"sync"
	"syscall"
	"time"
)

var (
	daemonStartTime time.Time
	daemonMux       *http.ServeMux
	daemonServer    *http.Server
	daemonLogLock   sync.Mutex
)

// RunDaemon starts the HTTP listener on the specified port.
func RunDaemon(port int) error {
	// Auto-hide console window immediately so no terminal window remains on desktop
	hwnd, _, _ := procGetConsoleWindow.Call()
	if hwnd != 0 {
		procShowWindow.Call(hwnd, 0) // SW_HIDE = 0
	}

	daemonStartTime = time.Now()
	daemonPort = port
	addr := fmt.Sprintf("127.0.0.1:%d", port)
	if err := initDaemonKey(); err != nil { // CRP-343
		return err
	}
	go superviseDataService() // CRP-382 S1

	listener, err := net.Listen("tcp", addr)
	if err != nil {
		return fmt.Errorf("failed to bind to %s: %w", addr, err)
	}

	daemonMux = http.NewServeMux()

	// Register endpoints
	daemonMux.HandleFunc("/", handleStatusOrPing)
	daemonMux.HandleFunc("/ping", handleStatusOrPing)
	daemonMux.HandleFunc("/status", handleStatusOrPing)
	daemonMux.HandleFunc("/api/ping", handleStatusOrPing)
	daemonMux.HandleFunc("/api/status", handleStatusOrPing)

	daemonMux.HandleFunc("/execute", handleExecute)
	daemonMux.HandleFunc("/api/execute", handleExecute)
	daemonMux.HandleFunc("/action", handleExecute)
	daemonMux.HandleFunc("/api/action", handleExecute)

	daemonMux.HandleFunc("/api/elevation/consent", handleConsent) // CRP-511
	daemonMux.HandleFunc("/api/elevation/grants", handleElevationGrants)
	daemonMux.HandleFunc("/elevation/verify", handleElevationVerify) // CRP-343 D4 dry run
	daemonMux.HandleFunc("/api/elevation/verify", handleElevationVerify)

	daemonMux.HandleFunc("/open", handleOpen)
	daemonMux.HandleFunc("/api/open", handleOpen)

	daemonMux.HandleFunc("/foreground", handleForeground)
	daemonMux.HandleFunc("/api/foreground", handleForeground)

	daemonMux.HandleFunc("/stop", handleStop)
	daemonMux.HandleFunc("/api/stop", handleStop)

	daemonMux.HandleFunc("/proposals", handleProposals)
	daemonMux.HandleFunc("/proposals.json", handleProposals)
	daemonMux.HandleFunc("/api/proposals", handleProposals)

	// CRP-358 closing part (BUG-348 item 1): routes the pages still call from the legacy PowerShell daemon
	for _, p := range []string{"/set_priority", "/priority", "/api/set_priority", "/api/priority"} {
		daemonMux.HandleFunc(p, handleSetPriority)
	}
	for _, p := range []string{"/query_all_short_names", "/short_names_map"} {
		daemonMux.HandleFunc(p, handleQueryAllShortNames)
	}
	for _, p := range []string{"/print", "/export_pdf"} {
		daemonMux.HandleFunc(p, handlePrint)
	}
	for _, p := range []string{"/abort", "/abort_execution", "/api/abort"} {
		daemonMux.HandleFunc(p, handleAbort)
	}
	// BUG-429: Tool Explorer writes. Edits reach the store; the routes not implemented answer 501 (before, "/"
	// answered them with the status reply and the page reported success while nothing was stored).
	for _, p := range []string{"/sync_json", "/sync_overrides"} {
		daemonMux.HandleFunc(p, handleSyncOverrides)
	}
	for p := range toolActionRoutes {
		daemonMux.HandleFunc(p, handleToolAction)
	}

	daemonMux.HandleFunc("/session_state", handleSessionState)
	daemonMux.HandleFunc("/api/session_state", handleSessionState)

	daemonMux.HandleFunc("/hub-refresh", handleHubRefresh)
	daemonMux.HandleFunc("/api/hub-refresh", handleHubRefresh)

	daemonMux.HandleFunc("/log", handleLog)
	daemonMux.HandleFunc("/action_log", handleLog)
	daemonMux.HandleFunc("/telemetry", handleLog)
	daemonMux.HandleFunc("/report_incident", handleLog)
	daemonMux.HandleFunc("/intent_call", handleIntentCall) // CRP-410 O10: statistics of local do.exe calls

	daemonMux.HandleFunc("/logs", handleGetLogs)
	daemonMux.HandleFunc("/action_logs", handleGetLogs)
	daemonMux.HandleFunc("/actions", handleGetLogs)

	// Standard Displays & Assets (CRP-310 / CRP-309 / StandardDisplayFreshness)
	daemonMux.HandleFunc("/displays/activate", handleDisplayActivate) // CRP-414
	daemonMux.HandleFunc("/ext/poll", handleExtPoll)                  // CRP-414: LCM browser extension
	daemonMux.HandleFunc("/ext/status", handleExtStatus)
	daemonMux.HandleFunc("/displays/", handleDisplays)
	daemonMux.HandleFunc("/data/", handleData)                     // CRP-382 S2
	daemonMux.HandleFunc("/control/execute", handleControlExecute) // CRP-266
	daemonMux.HandleFunc("/review/act", handleReviewAct)           // CRP-532
	daemonMux.HandleFunc("/review/confirm", handleReviewConfirm) // CRP-535
	daemonMux.HandleFunc("/review/ticket", handleReviewTicket)   // CRP-540
	daemonMux.HandleFunc("/assets/", handleAssets)

	// CRP-410: display routes come from the registry (registry.go); handleStatusOrPing serves them.

	daemonMux.HandleFunc("/failure-analysis/", handleSnapshots)
	daemonMux.HandleFunc("/snapshots/", handleSnapshots)

	daemonServer = &http.Server{
		Handler:      guardMutations(requireCaller(daemonMux)), // BUG-347, CRP-343
		ReadTimeout:  120 * time.Second,
		WriteTimeout: 600 * time.Second,
	}

	fmt.Printf("[ONLINE] LCM DO Daemon listening on http://%s (PID: %d, Session: %d)\n",
		addr, os.Getpid(), GetCurrentSessionID())

	if err := daemonServer.Serve(listener); err != nil && err != http.ErrServerClosed {
		return fmt.Errorf("daemon server error: %w", err)
	}

	return nil
}

func writeJSON(w http.ResponseWriter, statusCode int, data interface{}) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(statusCode)
	if err := json.NewEncoder(w).Encode(data); err != nil {
		http.Error(w, fmt.Sprintf(`{"error":"%s"}`, err.Error()), http.StatusInternalServerError)
	}
}

func handleStatusOrPing(w http.ResponseWriter, r *http.Request) {
	// CRP-410: registered display routes, and the home page for a browser asking for /
	if entry := lookupDisplayByRoute(r.URL.Path); entry != nil {
		handleDisplayPage(entry)(w, r)
		return
	}
	if r.URL.Path == "/" && r.Method == http.MethodGet && acceptsHTML(r.Header.Get("Accept")) {
		if home := lookupDisplayByID("home"); home != nil {
			handleDisplayPage(home)(w, r)
			return
		}
	}
	if r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	var m runtime.MemStats
	runtime.ReadMemStats(&m)
	workingSetMB := float64(m.Sys) / (1024.0 * 1024.0)

	gitRoot := GetGitRoot()
	logPath := filepath.Join(gitRoot, "LCM_Inventory", "data", "logs", "do", "last_do.json")

	resp := StatusResponse{
		Status:           "ONLINE",
		Pid:              os.Getpid(),
		UptimeSec:        int64(time.Since(daemonStartTime).Seconds()),
		StandardDisplays: 1,
		User:             GetCurrentUsername(),
		WorkingSetMB:     workingSetMB,
		Version:          Version,
		SessionID:        GetCurrentSessionID(),
		LogFile:          logPath,
		Port:             GetDaemonPort(),
	}

	writeJSON(w, http.StatusOK, resp)
}

func handleExecute(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	body, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}

	req, errParse := parseExecuteBody(body)
	if errParse != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Missing or invalid command string"})
		return
	}

	cmdStr := strings.TrimSpace(req.Command)
	if cmdStr == "" {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Missing command string"})
		return
	}

	gitRoot := GetGitRoot()
	verdict := verifyLegalElevation(elevationRequest{Command: cmdStr, Authenticated: isAuthenticated(r), AskedElevated: req.Elevated, RemoteAddr: r.RemoteAddr}, gitRoot) // CRP-343 D3/D4
	if verdict.Elevate && !ownTokenElevated() {                                                                                                                           // CRP-477: a daemon that is not elevated grants nothing
		verdict.Elevate, verdict.Reason = false, "this daemon is not elevated: runs non-elevated"
	}
	elevate, decision := verdict.Elevate, verdict.Path+" path: "+verdict.Reason
	// CRP-511: a refused -elevated request of an administrator at the screen is offered to the operator, one-time
	if req.Elevated && !verdict.Elevate {
		script := commandScript(cmdStr, gitRoot)
		asked := elevationRequest{Command: cmdStr, Authenticated: isAuthenticated(r), AskedElevated: true, RemoteAddr: r.RemoteAddr}
		chain, errChain := callerChainFn(r.RemoteAddr, daemonPort)
		_, mayDialog, _ := agentRights(chain, loadPolicy(gitRoot).Agents)
		if possible, _ := consentPossible(asked, true, ownTokenElevated(), script); possible && errChain == nil && mayDialog {
			if err := http.NewResponseController(w).SetWriteDeadline(time.Time{}); err != nil {
				log.Printf("[DO] write deadline of a consent request not cleared: %v", err)
			}
			granted, why := requestConsent(cmdStr, daemonCaller(r), script, gitRoot, consentWait)
			verdict.Elevate, verdict.Reason = granted, why
			elevate, decision = granted, verdict.Path+" path: "+why
		}
	}
	if msg, refused := elevationRefusal(req.Elevated, verdict); refused { // BUG-421
		recordActionLog(ActionLog{
			Timestamp: time.Now().Format("2006-01-02 15:04:05"),
			Command:   cmdStr,
			ExitCode:  1,
			Status:    "REFUSED",
			Elevated:  false,
			Stderr:    msg,
			Path:      routeDaemon,
			Caller:    daemonCaller(r),
			Decision:  decision,
		})
		writeJSON(w, http.StatusOK, ExecuteResponse{
			Status:            "REFUSED",
			ExitCode:          1,
			Stderr:            msg,
			Command:           cmdStr,
			Elevated:          false,
			NoExit:            req.NoExit,
			WindowStyle:       req.WindowStyle,
			ElevationDecision: decision,
		})
		return
	}

	var run invocation
	if elevate {
		if run, err = elevatedInvocation(cmdStr, gitRoot); err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
			return
		}
	}

	// Synchronous execution branch
	if req.Sync {
		timeout := 60 * time.Second
		if req.TimeoutMs > 0 {
			timeout = time.Duration(req.TimeoutMs) * time.Millisecond
		}

		// BUG-502: the call may outlast the server write timeout while the operator lets it run
		if err := http.NewResponseController(w).SetWriteDeadline(time.Time{}); err != nil {
			log.Printf("[DO] write deadline of a synchronous call not cleared: %v", err)
		}

		var exitCode int
		var stdout, stderr string
		var durMs int64
		if elevate { // CRP-511: exactly the judged script, no shell reads the command text again
			exitCode, stdout, stderr, durMs = runCaptured(context.Background(), cmdStr, run.Program, run.Args, gitRoot, true, timeout)
		} else {
			exitCode, stdout, stderr, durMs = executeSynchronous(context.Background(), cmdStr, gitRoot, false, timeout)
		}

		status := "COMPLETED"
		if exitCode != 0 {
			status = "ERROR"
		}

		resp := ExecuteResponse{
			Status:            status,
			ExitCode:          exitCode,
			Stdout:            stdout,
			Stderr:            stderr,
			DurationMs:        durMs,
			Command:           cmdStr,
			Elevated:          elevate,
			NoExit:            req.NoExit,
			WindowStyle:       req.WindowStyle,
			ElevationDecision: decision,
		}

		// Record persistent log
		recordActionLog(ActionLog{
			Timestamp:  time.Now().Format("2006-01-02 15:04:05"),
			Command:    cmdStr,
			ExitCode:   exitCode,
			DurationMs: durMs,
			Status:     status,
			Elevated:   elevate,
			Stdout:     stdout,
			Stderr:     stderr,
			Path:       routeDaemon,
			Caller:     daemonCaller(r),
			Decision:   decision,
		})
		queueIntentCall(cmdStr, durMs) // CRP-410 O10

		writeJSON(w, http.StatusOK, resp)
		return
	}

	// Asynchronous dispatch branch
	var directExe string
	if elevate {
		directExe, err = startElevatedScript(run, req.NoExit, req.WindowStyle, gitRoot)
	} else {
		directExe, err = executeAsynchronous(cmdStr, false, req.NoExit, req.WindowStyle, gitRoot)
	}
	if err != nil {
		writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
		return
	}

	resp := ExecuteResponse{
		Status:            "DISPATCHED",
		ExitCode:          0,
		Command:           cmdStr,
		Elevated:          elevate,
		NoExit:            req.NoExit,
		WindowStyle:       req.WindowStyle,
		DirectExe:         directExe,
		ElevationDecision: decision,
	}

	recordActionLog(ActionLog{
		Timestamp:  time.Now().Format("2006-01-02 15:04:05"),
		Command:    cmdStr,
		ExitCode:   0,
		DurationMs: 0,
		Status:     "DISPATCHED",
		Elevated:   elevate,
		Path:       routeDaemon,
		Caller:     daemonCaller(r),
		Decision:   decision,
	})
	queueIntentCall(cmdStr, 0) // CRP-410 O10

	writeJSON(w, http.StatusOK, resp)
}

// parseExecuteBody reads an ExecuteRequest or a ControlHub ActionRequest (BUG-380 B13). The ActionRequest carries
// "command" at the top level AND its switches in "options"; before, a body with a top-level command parsed as
// ExecuteRequest and the options block was dropped, so {"options":{"sync":true}} ran asynchronously and the hub
// re-read the ledger before the action had written it.
func parseExecuteBody(body []byte) (ExecuteRequest, error) {
	var req ExecuteRequest
	var act struct {
		Action  string                 `json:"action"`
		Target  string                 `json:"target"`
		Command string                 `json:"command"`
		Options map[string]interface{} `json:"options"`
		Caller  string                 `json:"caller"`
	}
	errReq := json.Unmarshal(body, &req)
	errAct := json.Unmarshal(body, &act)
	if errReq != nil || strings.TrimSpace(req.Command) == "" {
		// attempt parsing as ActionRequest (e.g. from ControlHub /api/action)
		if errAct != nil || strings.TrimSpace(act.Command) == "" {
			return ExecuteRequest{}, fmt.Errorf("parse execute body: missing or invalid command string")
		}
		req.Command = act.Command
	}
	if errAct == nil {
		applyActionOptions(&req, act.Options)
	}
	return req, nil
}

// applyActionOptions copies the switches of an ActionRequest "options" block onto the request (BUG-380 B13).
// Present options win over top-level fields; absent options leave them unchanged.
func applyActionOptions(req *ExecuteRequest, options map[string]interface{}) {
	if options == nil {
		return
	}
	if s, ok := options["sync"].(bool); ok {
		req.Sync = s
	}
	if e, ok := options["elevated"].(bool); ok {
		req.Elevated = e
	}
	if ws, ok := options["windowStyle"].(string); ok { // CRP-361: e.g. Hidden for GUI starters
		req.WindowStyle = ws
	}
	if ne, ok := options["noExit"].(bool); ok {
		req.NoExit = ne
	}
	if t, ok := options["timeoutMs"].(float64); ok && t > 0 { // JSON numbers decode as float64
		req.TimeoutMs = int(t)
	}
}

// resolveProgram maps a command string to program and arguments (unchanged routing rules).
func resolveProgram(trimmed string, psArgs []string) (string, []string) {
	if isPowerShellCommand(trimmed) {
		return "pwsh.exe", append(psArgs, "-Command", trimmed)
	}
	tokens := splitCommandLine(trimmed)
	if len(tokens) > 0 && !strings.ContainsAny(trimmed, "|&><") {
		if exePath, err := exec.LookPath(tokens[0]); err == nil {
			return exePath, tokens[1:]
		}
	}
	return "cmd.exe", []string{"/c", trimmed}
}

// executeSynchronous runs cmdStr and captures its output. ownToken = true runs it with this process's own
// token: the daemon passes its elevation decision (its own token is elevated), the client's local path
// passes true (its own token is the caller's, CRP-361 T3); false starts it with the explorer token.
func executeSynchronous(ctx context.Context, cmdStr string, wsRoot string, ownToken bool, timeout time.Duration) (int, string, string, int64) {
	trimmed := strings.TrimSpace(cmdStr)
	program, args := resolveProgram(trimmed, []string{"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass"})
	return runCaptured(ctx, trimmed, program, args, wsRoot, ownToken, timeout)
}

// runCaptured runs program with args and captures its output; trimmed is the command as requested.
func runCaptured(ctx context.Context, trimmed, program string, args []string, wsRoot string, ownToken bool, timeout time.Duration) (int, string, string, int64) {
	start := time.Now()
	program, args = utf8Wrap(program, args) // CRP-511: status marks arrived as "??"

	if !ownToken { // CRP-343 D1: explorer token, medium integrity
		if p, err := exec.LookPath(program); err == nil {
			program = p
		}
		code, stdout, stderr, err := startUnelevatedRun(program, args, wsRoot, createNoWindow, true, timeout, true)
		if err != nil {
			return 1, "", err.Error(), time.Since(start).Milliseconds()
		}
		return code, stdout, stderr, time.Since(start).Milliseconds()
	}

	cmd := exec.CommandContext(ctx, program, args...)
	cmd.Dir = wsRoot
	cmd.SysProcAttr = &syscall.SysProcAttr{
		CreationFlags: createNoWindow,
	}
	if isCmdShell(program, args) { // BUG-409: cmd.exe gets its command line raw
		cmd.SysProcAttr.CmdLine = buildCommandLine(program, args)
	}

	var stdoutBuf, stderrBuf bytes.Buffer
	cmd.Stdout = &stdoutBuf
	cmd.Stderr = &stderrBuf

	// CRP-358: the running process is registered so POST /abort can end it
	runErr := cmd.Start()
	stopped := ""
	if runErr == nil {
		unregister := registerRun(cmd.Process.Pid, trimmed)
		tree, errTree := newProcessTree(cmd.Process.Pid) // BUG-502
		done := make(chan struct{})
		go func() {
			runErr = cmd.Wait()
			close(done)
		}()
		if stopped = awaitOrStop(done, timeout, cmd.Process.Pid, trimmed); stopped != "" {
			if !tree.terminate() {
				if errKill := cmd.Process.Kill(); errKill != nil {
					stopped += "; process not ended: " + errKill.Error()
				}
			}
			<-done
		}
		tree.close()
		unregister()
		if errTree != nil {
			fmt.Fprintf(&stderrBuf, "\n[DO] process tree not tracked: %v", errTree)
		}
	}
	dur := time.Since(start).Milliseconds()

	exitCode := 0
	if runErr != nil {
		if exitErr, ok := runErr.(*exec.ExitError); ok {
			exitCode = exitErr.ExitCode()
		} else {
			exitCode = 1
			if stderrBuf.Len() == 0 {
				stderrBuf.WriteString(runErr.Error())
			}
		}
	}

	if stopped != "" {
		fmt.Fprintf(&stderrBuf, "\n[DO] %s; process tree terminated", stopped)
		if exitCode == 0 {
			exitCode = 1
		}
	}

	return exitCode, stdoutBuf.String(), stderrBuf.String(), dur
}

// startElevatedScript starts the judged script detached, with the daemon's own token.
func startElevatedScript(run invocation, noExit bool, windowStyle, wsRoot string) (string, error) {
	args := append([]string{}, run.Args...)
	if noExit && isCmdShell(run.Program, args) {
		args[0] = "/k"
	} else if noExit {
		args = append([]string{"-NoExit"}, args...)
	}
	var flags uint32 = createNewConsole
	if strings.EqualFold(windowStyle, "Hidden") && !noExit {
		flags = createNoWindow
	}
	if err := startDetached(run.Program, args, wsRoot, flags); err != nil {
		return "", fmt.Errorf("failed asynchronous dispatch: %w", err)
	}
	return run.Program, nil
}

// executeAsynchronous starts cmdStr detached; ownToken as for executeSynchronous (CRP-361).
func executeAsynchronous(cmdStr string, ownToken bool, noExit bool, windowStyle string, wsRoot string) (string, error) {
	trimmed := strings.TrimSpace(cmdStr)

	var program string
	var args []string
	directExe := ""
	tokens := splitCommandLine(trimmed)
	if len(tokens) > 0 && !noExit {
		// BUG-409: a first word that resolves to an .exe runs directly also without the .exe suffix
		// (e.g. notepad++), unless the command uses shell operators that need cmd.exe
		explicitExe := strings.HasSuffix(strings.ToLower(tokens[0]), ".exe")
		if explicitExe || !strings.ContainsAny(trimmed, "|&><") {
			if exePath, err := exec.LookPath(tokens[0]); err == nil && strings.HasSuffix(strings.ToLower(exePath), ".exe") {
				program, args, directExe = exePath, tokens[1:], exePath
			}
		}
	}
	if program == "" {
		if isPowerShellCommand(trimmed) {
			psArgs := []string{"-NoProfile", "-ExecutionPolicy", "Bypass"}
			if noExit {
				psArgs = append(psArgs, "-NoExit")
			}
			cmdToRun := trimmed
			if !noExit && !strings.Contains(strings.ToLower(cmdToRun), "exit") {
				cmdToRun = cmdToRun + "; exit"
			}
			program, args = "pwsh.exe", append(psArgs, "-Command", cmdToRun)
		} else {
			cmdFlag := "/c"
			if noExit {
				cmdFlag = "/k"
			}
			program, args = "cmd.exe", []string{cmdFlag, trimmed}
		}
	}

	var flags uint32 = createNewConsole
	if strings.EqualFold(windowStyle, "Hidden") && !noExit {
		flags = createNoWindow
	}

	if !ownToken { // CRP-343 D1: explorer token, medium integrity
		if p, err := exec.LookPath(program); err == nil {
			program = p
		}
		if _, _, _, err := startUnelevated(program, args, wsRoot, flags, false, 0); err != nil {
			return "", fmt.Errorf("failed non-elevated dispatch: %w", err)
		}
		return directExe, nil
	}

	if p, err := exec.LookPath(program); err == nil {
		program = p
	}
	// BUG-421: no os/exec here; it gives the child the null device as stdin and an interactive console closed at once.
	// buildCommandLine keeps the raw cmd.exe command line of BUG-409.
	if err := startDetached(program, args, wsRoot, flags); err != nil {
		return "", fmt.Errorf("failed asynchronous dispatch: %w", err)
	}
	return directExe, nil
}

func isPowerShellCommand(cmd string) bool {
	if strings.HasPrefix(cmd, "&") || strings.Contains(cmd, ".ps1") || strings.HasPrefix(cmd, "$") {
		return true
	}
	lower := strings.ToLower(cmd)
	if strings.Contains(lower, "get-") || strings.Contains(lower, "set-") ||
		strings.Contains(lower, "invoke-") || strings.Contains(lower, "test-") ||
		strings.Contains(lower, "new-") || strings.Contains(lower, "start-") ||
		strings.Contains(lower, "stop-") || strings.Contains(lower, "-file ") {
		return true
	}
	return false
}

func splitCommandLine(cmd string) []string {
	var args []string
	var current strings.Builder
	inQuote := false
	quoteChar := byte(0)

	for i := 0; i < len(cmd); i++ {
		c := cmd[i]
		if inQuote {
			if c == quoteChar {
				inQuote = false
			} else {
				current.WriteByte(c)
			}
		} else {
			if c == '"' || c == '\'' {
				inQuote = true
				quoteChar = c
			} else if c == ' ' || c == '\t' {
				if current.Len() > 0 {
					args = append(args, current.String())
					current.Reset()
				}
			} else {
				current.WriteByte(c)
			}
		}
	}
	if current.Len() > 0 {
		args = append(args, current.String())
	}
	return args
}

func handleOpen(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	body, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}

	var req OpenRequest
	if err := json.Unmarshal(body, &req); err != nil {
		var altReq struct {
			URL string `json:"url"`
		}
		if errAlt := json.Unmarshal(body, &altReq); errAlt == nil && altReq.URL != "" {
			req.Target = altReq.URL
		} else {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Invalid JSON: " + err.Error()})
			return
		}
	}

	target := strings.TrimSpace(req.Target)
	if target == "" {
		if strings.TrimSpace(req.URL) != "" {
			target = strings.TrimSpace(req.URL)
		} else if strings.TrimSpace(req.FilePath) != "" {
			target = strings.TrimSpace(req.FilePath)
		}
	}
	if target == "" {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Target cannot be empty"})
		return
	}

	// Launch target using Windows Shell, non-elevated (CRP-343, anti-GUI-poisoning invariant)
	if _, _, _, err := startUnelevated("C:\\Windows\\System32\\cmd.exe", []string{"/c", "start", "", target}, "", createNoWindow, false, 0); err != nil {
		writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "Failed to launch target: " + err.Error()})
		return
	}

	if req.Foreground && req.Title != "" {
		go func(title string) {
			time.Sleep(300 * time.Millisecond)
			BringWindowToForeground(title)
		}(req.Title)
	}

	writeJSON(w, http.StatusOK, map[string]interface{}{
		"status": "OPENED",
		"target": target,
	})
}

func handleForeground(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	body, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}

	var req ForegroundRequest
	if err := json.Unmarshal(body, &req); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Invalid JSON: " + err.Error()})
		return
	}

	waitMs := req.WaitMs
	if waitMs < 0 {
		waitMs = 0
	} else if waitMs > 30000 {
		waitMs = 30000
	}
	found, active := WaitForWindowForeground(req.Title, waitMs)
	writeJSON(w, http.StatusOK, map[string]interface{}{
		"status": "OK",
		"title":  req.Title,
		"found":  found,
		"active": active,
	})
}

func handleStop(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	writeJSON(w, http.StatusOK, map[string]string{"status": "STOPPING"})
	stopDataService() // CRP-382 S1

	go func() {
		time.Sleep(200 * time.Millisecond)
		ctx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
		defer cancel()
		if daemonServer != nil {
			_ = daemonServer.Shutdown(ctx)
		}
		os.Exit(0)
	}()
}

func handleProposals(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	// CRP-358 step 5: the ledger document is the export of proposals.db (tables and docs/Proposals/_blobs/),
	// produced by the generated launcher (registered interpreter, RULE-PY-010) with the explorer token
	// (CRP-343: data reads never run elevated). The launcher echoes a header line, so the export goes to a file.
	gitRoot := GetGitRoot()
	launcher := filepath.Join(gitRoot, "LCM_Inventory", "DoT", "lcmproposalstore.cmd")
	data, err := exportLedger(gitRoot, launcher)
	if err != nil {
		writeJSON(w, http.StatusInternalServerError, map[string]string{"error": "ledger export failed: " + err.Error()})
		return
	}

	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(http.StatusOK)
	_, _ = w.Write(data)
}

// exportLedger runs the ledger export into a fresh temporary file and returns its content (CRP-358).
func exportLedger(gitRoot string, launcher string) ([]byte, error) {
	if _, err := os.Stat(launcher); err != nil {
		return nil, fmt.Errorf("launcher not found: %s", launcher)
	}
	target := filepath.Join(os.TempDir(), fmt.Sprintf("lcm-ledger-export-%d-%d.json", os.Getpid(), time.Now().UnixNano()))
	defer os.Remove(target)
	program := "cmd.exe"
	if p, err := exec.LookPath(program); err == nil {
		program = p
	}
	args := []string{"/c", launcher, "--action", "export", "--output", target}
	code, _, stderr, err := startUnelevated(program, args, gitRoot, createNoWindow, true, 60*time.Second)
	if err != nil {
		return nil, err
	}
	if code != 0 {
		return nil, fmt.Errorf("exit %d: %s", code, strings.TrimSpace(stderr))
	}
	return os.ReadFile(target)
}

func handleSessionState(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	gitRoot := GetGitRoot()
	sessPath := filepath.Join(gitRoot, "LCM_Inventory", "data", "session_state", "active_session.json")

	data, err := os.ReadFile(sessPath)
	if err != nil {
		writeJSON(w, http.StatusOK, map[string]interface{}{
			"operating_mode":  "GOVERNED_IMPLEMENTATION",
			"active_gate":     "STEP_001",
			"search_radius":   2,
			"settled_facts":   make([]string, 0),
			"open_hypotheses": make([]string, 0),
			"circuit_breaker": false,
		})
		return
	}

	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(http.StatusOK)
	_, _ = w.Write(data)
}

func handleLog(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	body, err := io.ReadAll(r.Body)
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}

	var log ActionLog
	if err := json.Unmarshal(body, &log); err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Invalid log payload: " + err.Error()})
		return
	}

	if log.Timestamp == "" {
		log.Timestamp = time.Now().Format("2006-01-02 15:04:05")
	}

	recordActionLog(log)
	writeJSON(w, http.StatusOK, map[string]string{"status": "OK"})
}

func handleGetLogs(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}

	gitRoot := GetGitRoot()
	logPath := filepath.Join(gitRoot, "LCM_Inventory", "data", "logs", "do", "last_do.json")

	data, err := os.ReadFile(logPath)
	if err != nil {
		writeJSON(w, http.StatusOK, make([]interface{}, 0))
		return
	}

	var singleLog ActionLog
	if err := json.Unmarshal(data, &singleLog); err == nil {
		writeJSON(w, http.StatusOK, []ActionLog{singleLog})
		return
	}

	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(http.StatusOK)
	_, _ = w.Write(data)
}

func handleHubRefresh(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, map[string]interface{}{"status": "OK", "delivered": true})
}

// daemonCaller describes the requester of a daemon call for the log (CRP-361 T4).
func daemonCaller(r *http.Request) string {
	switch {
	case isBrowserRequest(r):
		return "browser " + r.Header.Get("Origin")
	case isAuthenticated(r):
		return "authenticated client " + r.RemoteAddr
	default:
		return "unauthenticated client " + r.RemoteAddr
	}
}

func recordActionLog(log ActionLog) {
	daemonLogLock.Lock()
	defer daemonLogLock.Unlock()

	gitRoot := GetGitRoot()
	logDir := filepath.Join(gitRoot, "LCM_Inventory", "data", "logs", "do")
	_ = os.MkdirAll(logDir, 0755)

	lastJSONPath := filepath.Join(logDir, "last_do.json")
	if bytes, err := json.MarshalIndent(log, "", "  "); err == nil {
		_ = os.WriteFile(lastJSONPath, bytes, 0644)
	}

	activityLogPath := filepath.Join(logDir, "do_activity.log")
	f, err := os.OpenFile(activityLogPath, os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0644)
	if err == nil {
		defer func() {
			_ = f.Close()
		}()
		line := fmt.Sprintf("[%s] %s | Path: %s | Caller: %s | Status: %s | ExitCode: %d | Duration: %dms | Elevated: %t | Decision: %s\n",
			log.Timestamp, log.Command, log.Path, log.Caller, log.Status, log.ExitCode, log.DurationMs, log.Elevated, log.Decision)
		_, _ = f.WriteString(line)
	}
}

func handleDisplays(w http.ResponseWriter, r *http.Request) {
	// BUG-348: no cross-origin read access; only pages served by this daemon (same origin) read it.
	w.Header().Set("Cache-Control", "no-store, no-cache, must-revalidate")

	if r.Method == http.MethodOptions {
		w.WriteHeader(http.StatusNoContent)
		return
	}

	subPath := strings.TrimPrefix(r.URL.Path, "/displays/")
	parts := strings.Split(strings.Trim(subPath, "/"), "/")
	if len(parts) < 2 {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Invalid display endpoint"})
		return
	}

	kind := strings.ToLower(parts[0])
	id := strings.ToLower(parts[1])

	gitRoot := GetGitRoot()
	entry := lookupDisplayByID(id) // CRP-410: registry
	artifactPath := displayArtifactFile(gitRoot, entry)
	if entry == nil || artifactPath == "" {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "Unknown display identity: " + id})
		return
	}

	// CRP-335: a refresh request rebuilds the display from its current data before the revision is computed.
	// CRP-382: a live display renders only on a format change; its data comes from the data service.
	live := isLiveDisplay(entry)
	if kind == "refresh" {
		if r.Method != http.MethodPost {
			writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Display refresh requires POST"})
			return
		}
		if live && !formatStale(gitRoot, entry) {
			// no render: data changes reach the page through the data revision
		} else if err := renderDisplay(gitRoot, entry.DisplayID); err != nil {
			writeJSON(w, http.StatusOK, map[string]interface{}{
				"state":     "Failed",
				"error":     err.Error(),
				"statusUrl": "/displays/status/" + id,
			})
			return
		}
	}

	var modTime int64
	publishedAt := time.Now()
	if fi, err := os.Stat(artifactPath); err == nil {
		modTime = fi.ModTime().UnixNano()
		publishedAt = fi.ModTime()
	} else {
		modTime = publishedAt.UnixNano()
	}
	revision := fmt.Sprintf("rev-%d", modTime)
	presRev := fmt.Sprintf("pres-%d", modTime)

	if live && (kind == "refresh" || kind == "status" || kind == "data") {
		serveLiveDisplay(w, kind, id, entry, presRev)
		return
	}

	switch kind {
	case "refresh", "status":
		writeJSON(w, http.StatusOK, map[string]interface{}{
			"state":                "Current",
			"error":                "",
			"revision":             revision,
			"presentationRevision": presRev,
			"statusUrl":            "/displays/status/" + id,
			"publishedAt":          publishedAt.Format("2006-01-02 15:04:05"),
			"source":               renderSource(entry), // CRP-419, RULE-DSP-017
		})
	case "data":
		dataBytes, err := os.ReadFile(artifactPath)
		if err != nil {
			writeJSON(w, http.StatusNotFound, map[string]string{"error": "Artifact not found"})
			return
		}
		content := string(dataBytes)
		startTag := `<script id="lcm-display-data" type="application/json">`
		tagLen := len(startTag)
		startIdx := strings.Index(content, startTag)
		if startIdx == -1 {
			startTag = `<script type="application/json" id="lcm-display-data">`
			tagLen = len(startTag)
			startIdx = strings.Index(content, startTag)
		}
		endTag := `</script>`
		if startIdx != -1 {
			startIdx += tagLen
			endIdx := strings.Index(content[startIdx:], endTag)
			if endIdx != -1 {
				jsonPayload := content[startIdx : startIdx+endIdx]
				w.Header().Set("X-LCM-Display-Revision", revision)
				w.Header().Set("Content-Type", "application/json; charset=utf-8")
				w.WriteHeader(http.StatusOK)
				w.Write([]byte(jsonPayload))
				return
			}
		}
		w.Header().Set("X-LCM-Display-Revision", revision)
		writeJSON(w, http.StatusOK, map[string]interface{}{})
	case "content":
		dataBytes, err := os.ReadFile(artifactPath)
		if err != nil {
			writeJSON(w, http.StatusNotFound, map[string]string{"error": "Artifact not found"})
			return
		}
		w.Header().Set("X-LCM-Display-Revision", revision)
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.WriteHeader(http.StatusOK)
		w.Write(dataBytes)
	default:
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Unknown kind: " + kind})
	}
}

// serveLiveDisplay answers status, refresh and data of a live display from the data service (CRP-382 T2/T4): the
// revision is the data revision, publishedAt the time of the data, source names its origin.
func serveLiveDisplay(w http.ResponseWriter, kind string, id string, entry *displayEntry, presRev string) {
	if kind == "data" {
		body, rev, err := displayDataPayload(entry)
		if err != nil {
			writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": err.Error()})
			return
		}
		w.Header().Set("X-LCM-Display-Revision", "data-"+rev)
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		w.WriteHeader(http.StatusOK)
		_, _ = w.Write(body)
		return
	}
	rev, err := displayDataRevision(entry)
	if err != nil {
		writeJSON(w, http.StatusOK, map[string]interface{}{
			"state":     "Failed",
			"error":     err.Error(),
			"statusUrl": "/displays/status/" + id,
		})
		return
	}
	writeJSON(w, http.StatusOK, map[string]interface{}{
		"state":                "Current",
		"error":                "",
		"revision":             "data-" + rev.Revision,
		"presentationRevision": presRev,
		"statusUrl":            "/displays/status/" + id,
		"publishedAt":          rev.AsOf,
		"source":               rev.Source,
	})
}

func handleDisplayPage(entry *displayEntry) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		// BUG-348: no cross-origin read access; only pages served by this daemon (same origin) read it.
		w.Header().Set("Cache-Control", "no-store, no-cache, must-revalidate")
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("Content-Security-Policy", "default-src 'self' vscode-webview:; script-src 'self' 'unsafe-inline' vscode-webview:; style-src 'self' 'unsafe-inline' vscode-webview:; connect-src 'self' http://127.0.0.1:* http://localhost:* vscode-webview:; font-src 'self' data: vscode-webview:; img-src 'self' data: vscode-webview:; frame-src 'self' vscode-webview:; frame-ancestors 'self' vscode-webview:; object-src 'none'; base-uri 'self'")

		if r.Method == http.MethodOptions {
			w.WriteHeader(http.StatusNoContent)
			return
		}

		gitRoot := GetGitRoot()
		if isLiveDisplay(entry) && formatStale(gitRoot, entry) { // CRP-382: the template changed
			if err := renderDisplay(gitRoot, entry.DisplayID); err != nil {
				log.Printf("render of live display %s failed: %v", entry.DisplayID, err)
			}
		}
		artifactPath := displayArtifactFile(gitRoot, entry)
		dataBytes, err := os.ReadFile(artifactPath)
		if artifactPath == "" || err != nil {
			writeJSON(w, http.StatusNotFound, map[string]string{"error": "Artifact not found for display: " + entry.DisplayID})
			return
		}

		var modTime int64
		if fi, err := os.Stat(artifactPath); err == nil {
			modTime = fi.ModTime().UnixNano()
		} else {
			modTime = time.Now().UnixNano()
		}
		presRev := fmt.Sprintf("pres-%d", modTime)
		rev := fmt.Sprintf("rev-%d", modTime)
		w.Header().Set("X-LCM-Display-Revision", rev)

		htmlStr := injectDisplayNav(injectKeyScript(string(dataBytes)), entry) // CRP-343, CRP-410
		stripCORS(w)
		headIdx := strings.Index(strings.ToLower(htmlStr), "<head")
		if headIdx != -1 {
			closeHeadTag := strings.Index(htmlStr[headIdx:], ">")
			if closeHeadTag != -1 {
				insertPos := headIdx + closeHeadTag + 1
				marker := fmt.Sprintf("\n  <meta name=\"lcm-presentation-revision\" content=\"%s\">", presRev)
				htmlStr = htmlStr[:insertPos] + marker + htmlStr[insertPos:]
			}
		}

		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.WriteHeader(http.StatusOK)
		w.Write([]byte(htmlStr))
	}
}

func handleAssets(w http.ResponseWriter, r *http.Request) {
	// BUG-348: no cross-origin read access; only pages served by this daemon (same origin) read it.
	w.Header().Set("Cache-Control", "no-store, no-cache, must-revalidate")

	if r.Method == http.MethodOptions {
		w.WriteHeader(http.StatusNoContent)
		return
	}

	gitRoot := GetGitRoot()
	leaf := filepath.Base(r.URL.Path)
	assetPath := filepath.Join(gitRoot, "LCM_Inventory", "assets", leaf)

	if _, err := os.Stat(assetPath); os.IsNotExist(err) {
		if strings.EqualFold(leaf, "standard-table-display.css") || strings.EqualFold(leaf, "standardtabledisplay.css") {
			assetPath = filepath.Join(gitRoot, "LCM_Inventory", "assets", "StandardTableDisplay.css")
		}
	}

	data, err := os.ReadFile(assetPath)
	if err != nil {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "Asset not found: " + leaf})
		return
	}

	ext := strings.ToLower(filepath.Ext(leaf))
	switch ext {
	case ".css":
		w.Header().Set("Content-Type", "text/css; charset=utf-8")
	case ".js":
		w.Header().Set("Content-Type", "application/javascript; charset=utf-8")
	case ".json":
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
	case ".html":
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		data = []byte(injectKeyScript(string(data))) // CRP-343
		stripCORS(w)
	default:
		w.Header().Set("Content-Type", "application/octet-stream")
	}

	w.WriteHeader(http.StatusOK)
	w.Write(data)
}

func handleSnapshots(w http.ResponseWriter, r *http.Request) {
	// BUG-348: no cross-origin read access; only pages served by this daemon (same origin) read it.
	w.Header().Set("Cache-Control", "no-store, no-cache, must-revalidate")

	if r.Method == http.MethodOptions {
		w.WriteHeader(http.StatusNoContent)
		return
	}

	gitRoot := GetGitRoot()
	relPath := strings.TrimPrefix(r.URL.Path, "/")
	filePath := filepath.Join(gitRoot, "LCM_Inventory", "data", "artifacts", filepath.FromSlash(relPath))

	data, err := os.ReadFile(filePath)
	if err != nil {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "Snapshot file not found: " + relPath})
		return
	}

	ext := strings.ToLower(filepath.Ext(filePath))
	switch ext {
	case ".html":
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		data = []byte(injectDisplayNav(injectKeyScript(string(data)), lookupDisplayByID("failure-analysis"))) // CRP-343, CRP-410
		stripCORS(w)
	case ".json":
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
	case ".css":
		w.Header().Set("Content-Type", "text/css; charset=utf-8")
	case ".js":
		w.Header().Set("Content-Type", "application/javascript; charset=utf-8")
	default:
		w.Header().Set("Content-Type", "text/plain; charset=utf-8")
	}

	w.WriteHeader(http.StatusOK)
	w.Write(data)
}

// displayRenderLock serializes display renders (CRP-335): one renderer process at a time.
var displayRenderLock sync.Mutex

// renderDisplay runs the shared PowerShell display renderer synchronously (timeout 120 s, CRP-335).
// Identities the renderer does not support are left as they are (no error).
func renderDisplay(gitRoot string, id string) error {
	if entry := lookupDisplayByID(id); entry == nil || !entry.Renderable { // CRP-410: registry
		return nil
	}
	displayRenderLock.Lock()
	defer displayRenderLock.Unlock()

	logDir := filepath.Join(gitRoot, "LCM_Inventory", "data", "logs", "lcm", "displays")
	if err := os.MkdirAll(logDir, 0o755); err != nil {
		return fmt.Errorf("create display log directory: %w", err)
	}
	logPath := filepath.Join(logDir, fmt.Sprintf("%s-%s-daemon.log", id, time.Now().Format("20060102_150405")))
	worker := filepath.Join(gitRoot, "LCM_Inventory", "tools", "Invoke-LcmDisplayRender.ps1")

	// Renderer runs non-elevated (CRP-343): artifacts stay owned by the operator account.
	pwsh, err := exec.LookPath("pwsh.exe")
	if err != nil {
		return fmt.Errorf("render display %s: pwsh.exe not found: %w", id, err)
	}
	code, stdout, stderr, err := startUnelevated(pwsh, []string{"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", worker, "-DisplayId", id, "-LogPath", logPath}, gitRoot, createNoWindow, true, 120*time.Second)
	if err != nil {
		return fmt.Errorf("render display %s failed (log %s): %w", id, logPath, err)
	}
	if code != 0 {
		return fmt.Errorf("render display %s failed (log %s): exit %d: %s", id, logPath, code, strings.TrimSpace(stdout+" "+stderr))
	}
	return nil
}
