/*
================================================================================
FILE NAME      : client.go
PACKAGE        : main
DESCRIPTION    : CLI Client dispatcher connecting to the Port 9876 LCM Desktop Daemon.
AUTHOR         : Rolf
DATE CREATED   : 2026-11-11 00:00:00
LAST MODIFIED  : 2026-12-30 18:51:05
VERSION        : 11.0.2
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-11-11 - 10.0.0: Initial implementation.
2026-11-17 - 10.2.4: CRP-343 sends the daemon key (X-LCM-Key) after verifying that the
                     port listener is this same do.exe binary (serverid.go).
2026-11-19 - 10.2.8: CRP-361 DO-Little: routeDecision picks the local path (caller's own token) or
                     the daemon; -explain shows the route without executing, -daemon forces it.
                     GetGitRoot derives the root from the binary location (no fixed D: path).
2026-11-20 - 10.2.9: BUG-380 B13 version strings only (binary 10.2.9, daemon parseExecuteBody).
2026-12-21 - 10.2.10: BUG-421 a refused elevation (daemon status REFUSED) prints the reason and exits 1 in
                      both modes; -h states that -elevated is granted only for elevated atoms.
2026-12-24 - 10.2.22: CRP-430 do -v prints the one version constant (version.go) instead of the stale literal v10.2.10.
2026-12-30 15:28:37 - 11.0.1: BUG-496 a sandbox daemon is started the same way, by lcm_sandbox.py awake (operator: symmetry).
2026-12-30 13:33:54 - 11.0.1: BUG-496 a daemon that does not listen is started through its logon task before the call is
                     sent; a timeout is reported as timeout (the call is never sent twice); -h prints the version.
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
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"time"
)

// RunClient executes the CLI client workflow, parsing flags and dispatching HTTP request to port 9876.
func RunClient(args []string) (int, error) {
	port := GetDaemonPort()
	daemonURL := fmt.Sprintf("http://127.0.0.1:%d", port)

	var (
		elevated    bool
		syncMode    bool
		noExit      bool
		forceDaemon bool
		explain     bool
		timeoutSec  int = 30
		cmdParts    []string
	)

	// Custom flag parsing to allow natural syntax: do "es.exe query" -sync or do -sync Get-Date
	for i := 0; i < len(args); i++ {
		arg := args[i]
		switch strings.ToLower(arg) {
		case "-elevated", "--elevated", "-e":
			elevated = true
		case "-sync", "--sync", "-s":
			syncMode = true
		case "-noexit", "--noexit", "-k":
			noExit = true
		case "-daemon", "--daemon":
			forceDaemon = true
		case "-explain", "--explain":
			explain = true
		case "-timeout", "--timeout", "-t":
			if i+1 < len(args) {
				t, err := strconv.Atoi(args[i+1])
				if err == nil && t > 0 {
					timeoutSec = t
					i++
				}
			}
		case "-command", "--command", "-c":
			if i+1 < len(args) {
				cmdParts = append(cmdParts, args[i+1])
				i++
			}
		case "status", "-status", "--status", "ping", "-ping":
			return CheckDaemonStatus(daemonURL)
		case "log", "logs", "stats":
			return ShowLastLog()
		case "-h", "--help", "-help", "help", "/?":
			PrintUsage()
			return 0, nil
		case "-v", "--version", "-version", "version":
			fmt.Println(ProductName + " client/daemon v" + Version + " (Go native single binary)")
			return 0, nil
		default:
			cmdParts = append(cmdParts, arg)
		}
	}

	commandStr := strings.TrimSpace(strings.Join(cmdParts, " "))
	if commandStr == "" {
		PrintUsage()
		return 1, fmt.Errorf("no command provided")
	}

	// CRP-361 T2: local or daemon.
	route, reason := routeDecision(clientRouteInput(commandStr, forceDaemon, elevated, syncMode, noExit, GetGitRoot()))
	if explain {
		fmt.Printf("route: %s (%s)\n", route, reason)
		return 0, nil
	}
	if route == routeLocal {
		return runLocal(commandStr, syncMode, noExit, timeoutSec, reason)
	}

	// BUG-496: never circumvent a missing daemon; start it, then send the call once.
	if err := ensureDaemon(port, startDaemonTask); err != nil {
		return 1, fmt.Errorf("this call needs the daemon (%s): %w; it does not run locally instead", reason, err)
	}

	reqPayload := ExecuteRequest{
		Command:     commandStr,
		Elevated:    elevated,
		Sync:        syncMode,
		NoExit:      noExit,
		WindowStyle: "Normal",
		TimeoutMs:   timeoutSec * 1000,
	}

	bodyBytes, err := json.Marshal(reqPayload)
	if err != nil {
		return 1, fmt.Errorf("failed to serialize request: %w", err)
	}

	// BUG-502: a synchronous call waits as long as the operator lets it run; a dispatch answers at once
	clientTimeout := time.Duration(timeoutSec+10) * time.Second
	if syncMode || elevated { // CRP-511: an -elevated request may wait for the operator
		clientTimeout = 0
	}
	client := &http.Client{Timeout: clientTimeout}
	ctx := context.Background()

	httpReq, err := http.NewRequestWithContext(ctx, http.MethodPost, daemonURL+"/execute", bytes.NewReader(bodyBytes))
	if err != nil {
		return 1, fmt.Errorf("failed to create HTTP request: %w", err)
	}
	httpReq.Header.Set("Content-Type", "application/json")
	if genuine, why := daemonIsGenuine(port); genuine { // CRP-343
		if k := readClientKey(); k != "" {
			httpReq.Header.Set(keyHeader, k)
		}
	} else {
		fmt.Fprintf(os.Stderr, "[DO] daemon key withheld: %s\n", why)
	}

	resp, err := client.Do(httpReq)
	if err != nil {
		return 1, sendError(reason, port, timeoutSec, err)
	}
	defer func() {
		_ = resp.Body.Close()
	}()

	respBytes, err := io.ReadAll(resp.Body)
	if err != nil {
		return 1, fmt.Errorf("failed to read response: %w", err)
	}

	var execResp ExecuteResponse
	err = json.Unmarshal(respBytes, &execResp)
	if err != nil {
		// Output raw text if JSON unmarshaling fails
		fmt.Println(string(respBytes))
		return 0, nil
	}

	if execResp.Status == "REFUSED" { // BUG-421
		_, _ = os.Stderr.WriteString(execResp.Stderr + "\n")
		return 1, nil
	}

	if syncMode {
		if execResp.Stdout != "" {
			_, _ = os.Stdout.WriteString(execResp.Stdout)
			if !strings.HasSuffix(execResp.Stdout, "\n") {
				_, _ = os.Stdout.WriteString("\n")
			}
		}
		if execResp.Stderr != "" {
			_, _ = os.Stderr.WriteString(execResp.Stderr)
			if !strings.HasSuffix(execResp.Stderr, "\n") {
				_, _ = os.Stderr.WriteString("\n")
			}
		}
		return execResp.ExitCode, nil
	}

	// Asynchronous dispatch receipt
	fmt.Printf("[DISPATCHED] Command: %s (Elevated: %t, NoExit: %t, Status: %s)\n",
		execResp.Command, execResp.Elevated, execResp.NoExit, execResp.Status)
	return 0, nil
}

// daemonListens reports whether something accepts connections on the daemon port.
func daemonListens(port int) bool {
	conn, err := net.DialTimeout("tcp", net.JoinHostPort("127.0.0.1", strconv.Itoa(port)), time.Second)
	if err != nil {
		return false
	}
	_ = conn.Close()
	return true
}

// daemonStartCommand names how the daemon of a tree is started: live through its logon task
// (tools/Register-LcmDesktopDaemon.ps1), a sandbox, which has no task, through `lcm_sandbox.py awake`.
func daemonStartCommand(sandbox bool, root, user string) []string {
	if sandbox {
		return []string{"cmd.exe", "/d", "/c", filepath.Join(root, "LCM_Inventory", "DoT", "lcmsandbox.cmd"), "awake"}
	}
	return []string{"schtasks.exe", "/run", "/tn", "LCM_DesktopDaemon_" + user}
}

// startDaemonTask starts the daemon that belongs to the tree of this binary.
func startDaemonTask() error {
	// awake waits for the daemon and its data service itself
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	command := daemonStartCommand(inSandbox(), ownRoot(), os.Getenv("USERNAME"))
	out, err := exec.CommandContext(ctx, command[0], command[1:]...).CombinedOutput()
	if err != nil {
		return fmt.Errorf("start the daemon task: %w (%s)", err, strings.TrimSpace(string(out)))
	}
	return nil
}

// ensureDaemon returns at once when the daemon listens; else it starts it and waits until it does.
func ensureDaemon(port int, start func() error) error {
	if daemonListens(port) {
		return nil
	}
	fmt.Fprintf(os.Stderr, "[DO] no daemon on port %d; starting it.\n", port)
	if err := start(); err != nil {
		return err
	}
	for deadline := time.Now().Add(15 * time.Second); time.Now().Before(deadline); time.Sleep(250 * time.Millisecond) {
		if daemonListens(port) {
			return nil
		}
	}
	return fmt.Errorf("the daemon did not start on port %d", port)
}

// sendError tells a timeout (the daemon has the call) from a daemon that could not be reached.
func sendError(reason string, port, timeoutSec int, err error) error {
	if os.IsTimeout(err) {
		return fmt.Errorf("no answer from the daemon within %d s (%s); it received the call and may still be running it, so it is not repeated (longer wait: -timeout <sec>): %w", timeoutSec+10, reason, err)
	}
	return fmt.Errorf("this call needs the daemon (%s), but the desktop daemon on port %d is unreachable (%w); it does not run locally instead", reason, port, err)
}

// CheckDaemonStatus queries /status on port 9876 and prints diagnostic telemetry.
func CheckDaemonStatus(daemonURL string) (int, error) {
	client := &http.Client{Timeout: 3 * time.Second}
	resp, err := client.Get(daemonURL + "/status")
	if err != nil {
		fmt.Printf("[OFFLINE] No LCM Desktop Daemon responding at %s: %v\n", daemonURL, err)
		return 1, nil
	}
	defer func() {
		_ = resp.Body.Close()
	}()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return 1, fmt.Errorf("failed reading status response: %w", err)
	}

	var status StatusResponse
	if err := json.Unmarshal(body, &status); err != nil {
		fmt.Println(string(body))
		return 0, nil
	}

	fmt.Printf("LCM Desktop Daemon Status:\n")
	fmt.Printf("  Status    : %s\n", status.Status)
	fmt.Printf("  PID       : %d\n", status.Pid)
	fmt.Printf("  User      : %s\n", status.User)
	fmt.Printf("  Session ID: %d\n", status.SessionID)
	fmt.Printf("  Uptime    : %d sec\n", status.UptimeSec)
	fmt.Printf("  Memory    : %.2f MB\n", status.WorkingSetMB)
	fmt.Printf("  Port      : %d\n", status.Port)
	fmt.Printf("  Version   : %s\n", status.Version)
	return 0, nil
}

// ShowLastLog reads and prints the most recent action telemetry log.
func ShowLastLog() (int, error) {
	gitRoot := GetGitRoot()
	logPath := filepath.Join(gitRoot, "LCM_Inventory", "data", "logs", "do", "last_do.json")

	data, err := os.ReadFile(logPath)
	if err != nil {
		fmt.Printf("No recent DO telemetry found at %s\n", logPath)
		return 0, nil
	}

	var log ActionLog
	if err := json.Unmarshal(data, &log); err != nil {
		fmt.Println(string(data))
		return 0, nil
	}

	fmt.Println("=== LAST LCM DO EXECUTION TELEMETRY ===")
	fmt.Printf("Timestamp : %s\n", log.Timestamp)
	fmt.Printf("Command   : %s\n", log.Command)
	fmt.Printf("Status    : %s\n", log.Status)
	fmt.Printf("Exit Code : %d\n", log.ExitCode)
	fmt.Printf("Duration  : %d ms\n", log.DurationMs)
	fmt.Printf("Elevated  : %t\n", log.Elevated)
	if log.Stdout != "" {
		fmt.Printf("Stdout    :\n%s\n", log.Stdout)
	}
	if log.Stderr != "" {
		fmt.Printf("Stderr    :\n%s\n", log.Stderr)
	}
	return 0, nil
}

// GetDaemonPort discovers daemon port from environment or returns default 9876.
func GetDaemonPort() int {
	pStr := os.Getenv("LCM_DAEMON_PORT")
	if pStr != "" {
		if p, err := strconv.Atoi(pStr); err == nil && p > 0 {
			return p
		}
	}
	if inSandbox() {
		return sandboxDaemonPort
	}
	return liveDaemonPort
}

// GetGitRoot resolves the root directory of the LCM workspace.
func GetGitRoot() string {
	if inSandbox() { // CRP-477: a sandbox binary never follows the live root variable
		return ownRoot()
	}
	root := os.Getenv("Git_Root")
	if root != "" && dirExists(root) {
		return root
	}
	// The git root is derived from this binary's location (<root>/LCM_Inventory/DoT/do.exe), never a fixed
	// drive path (operator 2026-11-19, CRP-253 sandboxing).
	if exe, err := os.Executable(); err == nil {
		candidate := filepath.Dir(filepath.Dir(filepath.Dir(exe)))
		if dirExists(filepath.Join(candidate, "LCM_Inventory")) {
			return candidate
		}
	}
	cwd, err := os.Getwd()
	if err == nil {
		return cwd
	}
	return "."
}

func dirExists(path string) bool {
	info, err := os.Stat(path)
	return err == nil && info.IsDir()
}

// PrintUsage displays interactive help for the do tool.
func PrintUsage() {
	fmt.Println("==========================================================================")
	fmt.Println(" LCM DO / UNIFIED TOOL GATEWAY (do.exe v" + Version + ")")
	fmt.Println("==========================================================================")
	fmt.Println("SYNOPSIS:")
	fmt.Println("  Unified execution gateway: simple calls run locally with the caller's rights,")
	fmt.Println("  elevation, de-elevation and windows without a desktop go to the Session 1 daemon (CRP-361).")
	fmt.Println("")
	fmt.Println("USAGE:")
	fmt.Println("  do <command> [-sync] [-elevated] [-noexit] [-timeout <sec>] [-daemon] [-explain]")
	fmt.Println("  do daemon [-port <port>]")
	fmt.Println("  do status")
	fmt.Println("  do log")
	fmt.Println("")
	fmt.Println("FLAGS:")
	fmt.Println("  -sync, -s      : Synchronous execution; captures and streams stdout/stderr.")
	fmt.Println("  -elevated, -e  : Requests elevation; the daemon grants it only when the command names an elevated")
	fmt.Println("                   action of an eligible tool for an admin user (CRP-427), else refuses (exit 1).")
	fmt.Println("  -noexit, -k    : Keeps console window open upon completion.")
	fmt.Println("  -timeout, -t   : Seconds (default: 30) after which a -sync call asks the operator: stop or keep waiting.")
	fmt.Println("  -daemon        : Always use the daemon (no local path).")
	fmt.Println("  -explain       : Print the route (local or daemon) and its reason; execute nothing.")
	fmt.Println("==========================================================================")
}
