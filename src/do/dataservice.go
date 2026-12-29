/*
================================================================================
FILE NAME      : dataservice.go
PACKAGE        : main
DESCRIPTION    : Resident data service of the standard displays (CRP-382 decision C): the daemon starts
                 LCM_Inventory/tools/lcm_data_service.py non-elevated through its DoT launcher, checks it,
                 restarts it, stops it on /stop and forwards GET /data/<view> to it (same origin as the
                 pages). Live displays (registry column data_views) get their revision and payload from it.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-19 00:00:00
LAST MODIFIED  : 2026-12-19 00:00:00
VERSION        : 10.2.15
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-19 - 10.2.15: CRP-382 S1/S2 initial. Supervision is a health check every 15 s (the daemon holds no
                      process handle of a detached non-elevated start); a start is attempted at most every
                      30 s. The service authenticates the daemon by the per-boot key (X-LCM-Key) and refuses
                      browser requests; it exits by itself when the daemon stops answering or its code changes.
================================================================================
Implementation Choices (CRP-382):
  - The interpreter comes from the generated launcher DoT/lcmdataservice.cmd (absolute path of the registered
    runtime, RULE-PY-010); the daemon has no SQLite access of its own.
  - /data/<view> passes status and body of the service through; the pages read it same-origin, so the key shim
    of the page adds nothing the service needs: the daemon presents its own key to the service.
Caveats: until the first health check succeeds (about 1 s after a daemon start) a data request waits up to 8 s.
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
	"net/url"
	"os"
	"os/exec"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

// dataServicePort is the service's listener on 127.0.0.1 (next to the daemon's 9876); LCM_DATA_SERVICE_PORT overrides.
func dataServicePort() int {
	if p, err := strconv.Atoi(strings.TrimSpace(os.Getenv("LCM_DATA_SERVICE_PORT"))); err == nil && p > 0 {
		return p
	}
	return GetDaemonPort() + 1
}

var (
	dataServiceClient    = &http.Client{Timeout: 30 * time.Second}
	dataServiceMu        sync.Mutex
	dataServiceLastStart time.Time
)

// dataServiceRequest sends one request with the daemon key to the service.
func dataServiceRequest(method string, path string) (*http.Response, error) {
	req, err := http.NewRequest(method, fmt.Sprintf("http://127.0.0.1:%d%s", dataServicePort(), path), nil)
	if err != nil {
		return nil, fmt.Errorf("data service request %s: %w", path, err)
	}
	req.Header.Set(keyHeader, daemonKey)
	resp, err := dataServiceClient.Do(req)
	if err != nil {
		return nil, fmt.Errorf("data service %s: %w", path, err)
	}
	return resp, nil
}

// dataServiceHealthy reports a 200 on /health within 2 s.
func dataServiceHealthy() bool {
	client := &http.Client{Timeout: 2 * time.Second}
	req, err := http.NewRequest(http.MethodGet, fmt.Sprintf("http://127.0.0.1:%d/health", dataServicePort()), nil)
	if err != nil {
		return false
	}
	req.Header.Set(keyHeader, daemonKey)
	resp, err := client.Do(req)
	if err != nil {
		return false
	}
	defer func() { _ = resp.Body.Close() }()
	return resp.StatusCode == http.StatusOK
}

// startDataService launches the service non-elevated through its launcher (at most every 30 s).
func startDataService() error {
	dataServiceMu.Lock()
	defer dataServiceMu.Unlock()
	if time.Since(dataServiceLastStart) < 30*time.Second {
		return nil
	}
	dataServiceLastStart = time.Now()
	gitRoot := GetGitRoot()
	launcher := filepath.Join(gitRoot, "LCM_Inventory", "DoT", "lcmdataservice.cmd")
	if _, err := os.Stat(launcher); err != nil {
		return fmt.Errorf("data service launcher not found: %s: %w", launcher, err)
	}
	program := "cmd.exe"
	if p, err := exec.LookPath(program); err == nil {
		program = p
	}
	args := []string{"/c", launcher, "serve", "--port", strconv.Itoa(dataServicePort()), "--daemon-port", strconv.Itoa(GetDaemonPort())}
	if _, _, _, err := startUnelevated(program, args, gitRoot, createNoWindow, false, 0); err != nil {
		return fmt.Errorf("start data service: %w", err)
	}
	log.Printf("data service started through %s (port %d)", launcher, dataServicePort())
	return nil
}

// ensureDataService starts the service when it does not answer and waits up to wait for its health.
func ensureDataService(wait time.Duration) error {
	if dataServiceHealthy() {
		return nil
	}
	if err := startDataService(); err != nil {
		return err
	}
	deadline := time.Now().Add(wait)
	for time.Now().Before(deadline) {
		time.Sleep(250 * time.Millisecond)
		if dataServiceHealthy() {
			return nil
		}
	}
	return fmt.Errorf("data service on port %d does not answer", dataServicePort())
}

// superviseDataService keeps the service running while the daemon runs.
func superviseDataService() {
	for {
		if err := ensureDataService(0); err != nil {
			log.Printf("data service supervision: %v", err)
		}
		time.Sleep(15 * time.Second)
	}
}

// stopDataService asks the service to end (best effort, used by /stop).
func stopDataService() {
	client := &http.Client{Timeout: 2 * time.Second}
	req, err := http.NewRequest(http.MethodPost, fmt.Sprintf("http://127.0.0.1:%d/stop", dataServicePort()), nil)
	if err != nil {
		return
	}
	req.Header.Set(keyHeader, daemonKey)
	resp, err := client.Do(req)
	if err != nil {
		return
	}
	_ = resp.Body.Close()
}

// dataServiceGet runs a GET against the service (starting it when needed) and returns status, headers and body.
func dataServiceGet(path string) (int, http.Header, []byte, error) {
	if err := ensureDataService(8 * time.Second); err != nil {
		return 0, nil, nil, err
	}
	resp, err := dataServiceRequest(http.MethodGet, path)
	if err != nil {
		return 0, nil, nil, err
	}
	defer func() { _ = resp.Body.Close() }()
	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return 0, nil, nil, fmt.Errorf("read data service answer %s: %w", path, err)
	}
	return resp.StatusCode, resp.Header, body, nil
}

// controlExecuteClient waits for a lifecycle action; the service ends it after 570 s.
var controlExecuteClient = &http.Client{Timeout: 590 * time.Second}

// handleControlExecute forwards POST /control/execute (CRP-266 step 3) to the data service. The body is the typed
// request (target, action, revision, details); no command string crosses this route. Authenticated callers only.
func handleControlExecute(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Cache-Control", "no-store")
	if r.Method != http.MethodPost {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	if !isAuthenticated(r) {
		writeJSON(w, http.StatusUnauthorized, map[string]string{"error": "the daemon key is required"})
		return
	}
	body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 65536))
	if err != nil {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "Failed reading body"})
		return
	}
	if err := ensureDataService(8 * time.Second); err != nil {
		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "data service unavailable: " + err.Error()})
		return
	}
	req, err := http.NewRequest(http.MethodPost, fmt.Sprintf("http://127.0.0.1:%d/control/execute", dataServicePort()), bytes.NewReader(body))
	if err != nil {
		writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
		return
	}
	req.Header.Set(keyHeader, daemonKey)
	req.Header.Set("Content-Type", "application/json")
	start := time.Now()
	resp, err := controlExecuteClient.Do(req)
	if err != nil {
		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "data service: " + err.Error()})
		return
	}
	defer func() { _ = resp.Body.Close() }()
	answer, err := io.ReadAll(resp.Body)
	if err != nil {
		writeJSON(w, http.StatusBadGateway, map[string]string{"error": "read data service answer: " + err.Error()})
		return
	}
	recordActionLog(ActionLog{
		Timestamp:  time.Now().Format("2006-01-02 15:04:05"),
		Command:    "control execute " + string(body),
		ExitCode:   0,
		DurationMs: time.Since(start).Milliseconds(),
		Status:     fmt.Sprintf("HTTP %d", resp.StatusCode),
		Path:       routeDaemon,
		Caller:     daemonCaller(r),
	})
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(resp.StatusCode)
	_, _ = w.Write(answer)
}

// handleData serves GET /data/<view>[?query] (CRP-382 S2): the service's JSON with source and asOf; /data/health
// is the service's health; an unknown view is 404, an unreachable service 503.
func handleData(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Cache-Control", "no-store, no-cache, must-revalidate")
	w.Header().Set("X-Content-Type-Options", "nosniff")
	if r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	name := strings.Trim(strings.TrimPrefix(r.URL.Path, "/data/"), "/")
	if name == "" || strings.ContainsAny(name, "/\\.") {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "Unknown data view: " + name})
		return
	}
	path := "/view/" + url.PathEscape(name)
	switch name {
	case "health":
		path = "/health"
	case "views":
		path = "/views"
	}
	if r.URL.RawQuery != "" {
		path += "?" + r.URL.RawQuery
	}
	status, _, body, err := dataServiceGet(path)
	if err != nil {
		writeJSON(w, http.StatusServiceUnavailable, map[string]string{"error": "data service unavailable: " + err.Error()})
		return
	}
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_, _ = w.Write(body)
}

// liveRevision is the data revision of a live display: revision, asOf and source of its views.
type liveRevision struct {
	Revision string `json:"revision"`
	AsOf     string `json:"asOf"`
	Source   string `json:"source"`
}

// displayDataRevision asks the service for the combined revision of a live display's views.
func displayDataRevision(entry *displayEntry) (liveRevision, error) {
	var rev liveRevision
	status, _, body, err := dataServiceGet("/revision?views=" + url.QueryEscape(strings.Join(entry.DataViews, ",")))
	if err != nil {
		return rev, err
	}
	if status != http.StatusOK {
		return rev, fmt.Errorf("data service revision of %s: HTTP %d: %s", entry.DisplayID, status, strings.TrimSpace(string(body)))
	}
	if err := json.Unmarshal(body, &rev); err != nil {
		return rev, fmt.Errorf("data service revision of %s: %w", entry.DisplayID, err)
	}
	return rev, nil
}

// displayDataPayload fetches the payload of a live display (object of its views) and its revision.
func displayDataPayload(entry *displayEntry) ([]byte, string, error) {
	status, header, body, err := dataServiceGet("/payload?views=" + url.QueryEscape(strings.Join(entry.DataViews, ",")))
	if err != nil {
		return nil, "", err
	}
	if status != http.StatusOK {
		return nil, "", fmt.Errorf("data service payload of %s: HTTP %d: %s", entry.DisplayID, status, strings.TrimSpace(string(body)))
	}
	return body, header.Get("X-LCM-Data-Revision"), nil
}
