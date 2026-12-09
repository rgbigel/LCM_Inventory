/*
================================================================================
FILE NAME      : legacy_routes_test.go
PACKAGE        : main
DESCRIPTION    : Unit tests of the legacy routes (CRP-358 closing part): short-name map, /print, /abort,
                 /set_priority input checks and the run registry. No tool is started.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-09
LAST MODIFIED  : 2026-12-09
VERSION        : 10.2.11
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-09 - 10.2.11: Initial tests.
================================================================================
*/

package main

import (
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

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
