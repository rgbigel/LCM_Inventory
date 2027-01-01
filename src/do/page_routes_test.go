/*
================================================================================
FILE NAME      : page_routes_test.go
PACKAGE        : main
DESCRIPTION    : Unit tests of the legacy routes (CRP-358 closing part): short-name map, /print, /abort,
                 /set_priority input checks and the run registry; Tool Explorer edits (BUG-429). No tool is started.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-09 00:00:00
LAST MODIFIED  : 2026-12-29 18:45:17
VERSION        : 11.0.0
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-09 - 10.2.11: Initial tests.
2026-12-22 - 10.2.12: BUG-429 override validation, field merge, overrides file, refused requests, 501 routes.
================================================================================
*/

package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestValidateOverrides(t *testing.T) {
	ok := map[string]map[string]interface{}{`General_Tools\tools\GoAdm.ps1`: {"Admin": float64(1), "Audience": "User"}}
	if err := validateOverrides(ok); err != nil {
		t.Fatalf("valid edit refused: %v", err)
	}
	bad := []map[string]map[string]interface{}{
		{},
		{"": {"Audience": "User"}},
		{"a.ps1": {}},
		{"a.ps1": {"RelativePath": "x"}},
		{"a.ps1": {"Admin": float64(4)}},
		{"a.ps1": {"Admin": float64(1.5)}},
		{"a.ps1": {"Admin": "admin"}},
	}
	for i, b := range bad {
		if err := validateOverrides(b); err == nil {
			t.Errorf("case %d accepted: %v", i, b)
		}
	}
}

func TestMergeOverridesKeepsOtherEntriesAndFields(t *testing.T) {
	stored := map[string]map[string]interface{}{
		"a.ps1": {"Admin": float64(3), "Category": "Utility"},
		"b.ps1": {"Audience": "User"},
	}
	mergeOverrides(stored, map[string]map[string]interface{}{
		"a.ps1": {"Admin": float64(1)},
		"c.ps1": {"Audience": "Developer"},
	})
	if stored["a.ps1"]["Admin"] != float64(1) || stored["a.ps1"]["Category"] != "Utility" {
		t.Fatalf("a.ps1 merged wrongly: %v", stored["a.ps1"])
	}
	if stored["b.ps1"]["Audience"] != "User" || stored["c.ps1"]["Audience"] != "Developer" {
		t.Fatalf("entries lost or missing: %v", stored)
	}
}

func TestWriteOverridesFile(t *testing.T) {
	path := filepath.Join(t.TempDir(), "tool_catalog_overrides.json")
	if err := os.WriteFile(path, []byte(`{"x.ps1": {"Description": "A & B <c>", "NoExit": false}}`), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := writeOverridesFile(path, map[string]map[string]interface{}{"x.ps1": {"Admin": float64(2)}}); err != nil {
		t.Fatalf("write failed: %v", err)
	}
	data, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(string(data), "A & B <c>") {
		t.Fatalf("text escaped or lost: %s", data)
	}
	var got map[string]map[string]interface{}
	if err := json.Unmarshal(data, &got); err != nil {
		t.Fatal(err)
	}
	if got["x.ps1"]["Admin"] != float64(2) || got["x.ps1"]["NoExit"] != false {
		t.Fatalf("merge result: %v", got)
	}
	if _, err := os.Stat(path + ".tmp"); !os.IsNotExist(err) {
		t.Fatalf("temporary file left behind")
	}
	if err := os.WriteFile(path, []byte("not json"), 0o644); err != nil {
		t.Fatal(err)
	}
	if err := writeOverridesFile(path, map[string]map[string]interface{}{"x.ps1": {"Admin": float64(1)}}); err == nil {
		t.Fatalf("unreadable file accepted")
	}
}

func TestSyncOverridesRefusesWithoutChange(t *testing.T) {
	withoutActionLog(t)
	for _, body := range []string{`not json`, `{"overrides": {}}`, `{"overrides": {"a.ps1": {"Admin": 9}}}`} {
		rec := httptest.NewRecorder()
		handleSyncOverrides(rec, httptest.NewRequest(http.MethodPost, "/sync_json", strings.NewReader(body)))
		if rec.Code != http.StatusBadRequest || !strings.Contains(rec.Body.String(), `"status":"ERROR"`) {
			t.Errorf("%s: code %d body %s", body, rec.Code, rec.Body.String())
		}
	}
	rec := httptest.NewRecorder()
	handleSyncOverrides(rec, httptest.NewRequest(http.MethodGet, "/sync_json", nil))
	if rec.Code != http.StatusMethodNotAllowed {
		t.Errorf("GET: code %d", rec.Code)
	}
}

func TestToolActionRoutesRunTheTool(t *testing.T) {
	withoutActionLog(t)
	old := toolActionRunner
	t.Cleanup(func() { toolActionRunner = old })
	var ran []string
	toolActionRunner = func(action string, requestFile string) (int, string, string, error) {
		ran = append(ran, action)
		return 0, "{\"status\":\"OK\"}\n", "", nil
	}
	for route := range toolActionRoutes {
		rec := httptest.NewRecorder()
		handleToolAction(rec, httptest.NewRequest(http.MethodPost, route, strings.NewReader(`{}`)))
		if rec.Code != http.StatusOK || !strings.Contains(rec.Body.String(), "OK") {
			t.Errorf("%s: code %d body %s", route, rec.Code, rec.Body.String())
		}
	}
	if len(ran) != len(toolActionRoutes) {
		t.Errorf("ran %v", ran)
	}
}

func withoutActionLog(t *testing.T) {
	t.Helper()
	old := actionLogSink
	actionLogSink = func(ActionLog) {}
	t.Cleanup(func() { actionLogSink = old })
}

func TestBuildShortNameMap(t *testing.T) {
	export := "header line\n[" +
		`{"Name":"A.ps1","ShortName":"ShowA","Aliases":["a1","ShowA"]},` +
		`{"Name":"B.py","ShortName":"B","Aliases":"b1"},` +
		`{"Name":"C.ps1","ShortName":"","Aliases":null},` +
		`{"Name":"","ShortName":"Ignored","Aliases":null}]`
	got, err := buildShortNameMap(export)
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if strings.Join(got["A.ps1"], ",") != "ShowA,a1" {
		t.Errorf("A.ps1 = %v, want [ShowA a1] (no duplicate)", got["A.ps1"])
	}
	if strings.Join(got["B.py"], ",") != "B,b1" {
		t.Errorf("B.py = %v, want [B b1] (single alias string)", got["B.py"])
	}
	if names, ok := got["C.ps1"]; !ok || names == nil || len(names) != 0 {
		t.Errorf("C.ps1 = %v, want an empty list", names)
	}
	if _, ok := got[""]; ok {
		t.Errorf("entry without name must be skipped")
	}
	if _, err := buildShortNameMap("not json"); err == nil {
		t.Errorf("non-JSON export must fail")
	}
}

func TestHandlePrint(t *testing.T) {
	withoutActionLog(t)
	rec := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodPost, "/print", strings.NewReader(`{"documentTitle":"T","action":"pdf"}`))
	handlePrint(rec, req)
	if rec.Code != http.StatusOK {
		t.Fatalf("status %d, want 200", rec.Code)
	}
	var body map[string]interface{}
	if err := json.Unmarshal(rec.Body.Bytes(), &body); err != nil {
		t.Fatalf("reply is not JSON: %v", err)
	}
	if body["status"] != "OK" || body["title"] != "T" || body["action"] != "pdf" || body["subsystem"] != "LCM" {
		t.Errorf("unexpected reply %v", body)
	}
	rec = httptest.NewRecorder()
	handlePrint(rec, httptest.NewRequest(http.MethodGet, "/print", nil))
	if rec.Code != http.StatusMethodNotAllowed {
		t.Errorf("GET status %d, want 405", rec.Code)
	}
}

func TestHandleAbortIdle(t *testing.T) {
	withoutActionLog(t)
	rec := httptest.NewRecorder()
	handleAbort(rec, httptest.NewRequest(http.MethodPost, "/abort", nil))
	var body map[string]interface{}
	if err := json.Unmarshal(rec.Body.Bytes(), &body); err != nil {
		t.Fatalf("reply is not JSON: %v", err)
	}
	if rec.Code != http.StatusOK || body["status"] != "IDLE" || body["success"] != true {
		t.Errorf("status %d reply %v, want 200 IDLE", rec.Code, body)
	}
}

func TestRunRegistry(t *testing.T) {
	unregister := registerRun(999999, "test")
	activeRunsLock.Lock()
	_, present := activeRuns[999999]
	activeRunsLock.Unlock()
	if !present {
		t.Fatalf("registered run missing")
	}
	unregister()
	activeRunsLock.Lock()
	_, present = activeRuns[999999]
	activeRunsLock.Unlock()
	if present {
		t.Errorf("run still registered after unregister")
	}
}

func TestHandleSetPriorityRejectsBadInput(t *testing.T) {
	withoutActionLog(t)
	for _, body := range []string{`{"id":0,"priority":3}`, `{"id":5,"priority":11}`, `{"id":"x","priority":1}`, `not json`} {
		rec := httptest.NewRecorder()
		handleSetPriority(rec, httptest.NewRequest(http.MethodPost, "/set_priority", strings.NewReader(body)))
		if rec.Code != http.StatusBadRequest {
			t.Errorf("body %s: status %d, want 400", body, rec.Code)
		}
	}
}
