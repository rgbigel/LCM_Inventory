/*
================================================================================
FILE NAME      : dataservice_test.go
PACKAGE        : main
DESCRIPTION    : Tests of the live display rules (CRP-382): live versus rendered display, format change
                 detection (artifact older than renderer or template), /data view name check.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-19 00:00:00
LAST MODIFIED  : 2026-12-19 00:00:00
VERSION        : 10.2.16
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-19 - 10.2.15: CRP-382 initial.
2026-12-19 - 10.2.16: CRP-382 S4 format sources in TestFormatStale.
================================================================================
*/

package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"
	"time"
)

func writeAt(t *testing.T, path string, at time.Time) {
	t.Helper()
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		t.Fatalf("mkdir: %v", err)
	}
	if err := os.WriteFile(path, []byte("x"), 0o644); err != nil {
		t.Fatalf("write: %v", err)
	}
	if err := os.Chtimes(path, at, at); err != nil {
		t.Fatalf("chtimes: %v", err)
	}
}

func TestIsLiveDisplay(t *testing.T) {
	if isLiveDisplay(nil) || isLiveDisplay(&displayEntry{DisplayID: "tools"}) {
		t.Fatal("a display without data views is not live")
	}
	if !isLiveDisplay(&displayEntry{DisplayID: "hub", DataViews: []string{"proposals"}}) {
		t.Fatal("a display with data views is live")
	}
}

func TestFormatStale(t *testing.T) {
	root := t.TempDir()
	base := time.Now().Add(-time.Hour)
	entry := &displayEntry{DisplayID: "hub", ArtifactPath: "a/ART.html", RendererPath: "t/Show.ps1",
		TemplatePath: "t/TPL.html", DataViews: []string{"proposals"}}
	if !formatStale(root, entry) {
		t.Fatal("missing artifact must count as a format change")
	}
	writeAt(t, filepath.Join(root, "t", "Show.ps1"), base)
	writeAt(t, filepath.Join(root, "t", "TPL.html"), base)
	writeAt(t, filepath.Join(root, "a", "ART.html"), base.Add(time.Minute))
	if formatStale(root, entry) {
		t.Fatal("artifact newer than renderer and template is current")
	}
	writeAt(t, filepath.Join(root, "t", "TPL.html"), base.Add(2*time.Minute))
	if !formatStale(root, entry) {
		t.Fatal("a newer template is a format change")
	}
	writeAt(t, filepath.Join(root, "a", "ART.html"), base.Add(3*time.Minute))
	writeAt(t, filepath.Join(root, "t", "Show.ps1"), base.Add(4*time.Minute))
	if !formatStale(root, entry) {
		t.Fatal("a newer renderer is a format change")
	}
	writeAt(t, filepath.Join(root, "a", "ART.html"), base.Add(5*time.Minute))
	entry.FormatPaths = []string{"m/Module.psm1"}
	writeAt(t, filepath.Join(root, "m", "Module.psm1"), base.Add(4*time.Minute))
	if formatStale(root, entry) {
		t.Fatal("an older format source is no format change")
	}
	writeAt(t, filepath.Join(root, "m", "Module.psm1"), base.Add(6*time.Minute))
	if !formatStale(root, entry) {
		t.Fatal("a newer format source is a format change")
	}
}

func TestControlExecuteNeedsKey(t *testing.T) {
	for method, want := range map[string]int{http.MethodGet: http.StatusMethodNotAllowed, http.MethodPost: http.StatusUnauthorized} {
		rec := httptest.NewRecorder()
		handleControlExecute(rec, httptest.NewRequest(method, "/control/execute", nil))
		if rec.Code != want {
			t.Fatalf("%s: got %d, want %d", method, rec.Code, want)
		}
	}
}

func TestHandleDataRefusesBadNames(t *testing.T) {
	for _, path := range []string{"/data/", "/data/..", "/data/a.b", "/data/a/b"} {
		rec := httptest.NewRecorder()
		handleData(rec, httptest.NewRequest(http.MethodGet, path, nil))
		if rec.Code != http.StatusNotFound {
			t.Fatalf("%s: want 404, got %d", path, rec.Code)
		}
	}
	rec := httptest.NewRecorder()
	handleData(rec, httptest.NewRequest(http.MethodPost, "/data/proposals", nil))
	if rec.Code != http.StatusMethodNotAllowed {
		t.Fatalf("POST: want 405, got %d", rec.Code)
	}
}
