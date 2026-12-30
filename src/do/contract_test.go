/*
================================================================================
FILE NAME      : contract_test.go
PACKAGE        : main
DESCRIPTION    : Tests of the DO gateway contract (docs/App#2-DOGateway/Requirements.md) as a caller sees it:
                 request sent, exit code returned, log written. A test server stands in for the daemon.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-30 20:30:00
LAST MODIFIED  : 2026-12-30 20:30:00
VERSION        : 11.0.2
GO VERSION     : 1.22+
ENCODING       : UTF-8 (no BOM)
================================================================================
CHANGE LOG:
2026-12-30 20:30:00 - 11.0.2: CRP-506 initial contract tests.
================================================================================
*/

package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

// fakeDaemon answers /execute with the given response and keeps the request it received.
func fakeDaemon(t *testing.T, answer ExecuteResponse) *ExecuteRequest {
	t.Helper()
	received := &ExecuteRequest{}
	server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if err := json.NewDecoder(r.Body).Decode(received); err != nil {
			t.Errorf("request body: %v", err)
		}
		writeJSON(w, http.StatusOK, answer)
	}))
	t.Cleanup(server.Close)
	address, err := url.Parse(server.URL)
	if err != nil {
		t.Fatalf("server address: %v", err)
	}
	t.Setenv("LCM_DAEMON_PORT", address.Port())
	return received
}

// REQ-DO-001, REQ-DO-007: the switches arrive at the daemon; -timeout is sent in milliseconds, default 30 s.
func TestContractSwitchesReachTheDaemon(t *testing.T) {
	received := fakeDaemon(t, ExecuteResponse{Status: "COMPLETED"})
	if code, err := RunClient([]string{"-daemon", "-sync", "-timeout", "7", "tool.exe one two"}); code != 0 || err != nil {
		t.Fatalf("code %d, err %v", code, err)
	}
	if received.Command != "tool.exe one two" || !received.Sync || received.Elevated || received.NoExit || received.TimeoutMs != 7000 {
		t.Fatalf("request %+v", *received)
	}
	received = fakeDaemon(t, ExecuteResponse{Status: "DISPATCHED"})
	if _, err := RunClient([]string{"-daemon", "-noexit", "tool.exe"}); err != nil {
		t.Fatal(err)
	}
	if received.Sync || !received.NoExit || received.TimeoutMs != 30000 {
		t.Fatalf("request %+v", *received)
	}
}

// REQ-DO-002: a synchronous call ends with the exit code of the command, a refusal with 1, no command with 1.
func TestContractExitCodes(t *testing.T) {
	fakeDaemon(t, ExecuteResponse{Status: "ERROR", ExitCode: 3})
	if code, err := RunClient([]string{"-daemon", "-sync", "tool.exe"}); code != 3 || err != nil {
		t.Fatalf("command exit: code %d, err %v", code, err)
	}
	fakeDaemon(t, ExecuteResponse{Status: "REFUSED", ExitCode: 1, Stderr: "refused"})
	if code, _ := RunClient([]string{"-daemon", "-sync", "tool.exe"}); code != 1 {
		t.Fatalf("refused: code %d", code)
	}
	fakeDaemon(t, ExecuteResponse{Status: "DISPATCHED"})
	if code, _ := RunClient([]string{"-daemon", "tool.exe"}); code != 0 {
		t.Fatalf("dispatch: code %d", code)
	}
	if code, err := RunClient([]string{"-sync"}); code != 1 || err == nil {
		t.Fatalf("no command: code %d, err %v", code, err)
	}
}

// REQ-DO-010: one line per call in do_activity.log and the last call in last_do.json.
func TestContractLog(t *testing.T) {
	if inSandbox() {
		t.Skip("a sandbox binary never follows Git_Root")
	}
	root := t.TempDir()
	t.Setenv("Git_Root", root)
	recordActionLog(ActionLog{Timestamp: "2026-12-30 00:00:00", Command: "tool.exe", Path: routeDaemon, Caller: "c", Status: "COMPLETED", Decision: "d"})
	folder := filepath.Join(root, "LCM_Inventory", "data", "logs", "do")
	line, err := os.ReadFile(filepath.Join(folder, "do_activity.log"))
	if err != nil {
		t.Fatal(err)
	}
	want := "[2026-12-30 00:00:00] tool.exe | Path: daemon | Caller: c | Status: COMPLETED | ExitCode: 0 | Duration: 0ms | Elevated: false | Decision: d\n"
	if string(line) != want {
		t.Fatalf("line %q", line)
	}
	last, err := os.ReadFile(filepath.Join(folder, "last_do.json"))
	if err != nil || !strings.Contains(string(last), `"command": "tool.exe"`) {
		t.Fatalf("last_do.json: %v %s", err, last)
	}
}
