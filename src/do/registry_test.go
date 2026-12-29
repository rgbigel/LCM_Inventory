/*
================================================================================
FILE NAME      : registry_test.go
PACKAGE        : main
DESCRIPTION    : Tests of the standard display registry (CRP-410): route and id lookup, artifact path
                 containment, Back target injection, home page for browsers at /.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-15 00:00:00
LAST MODIFIED  : 2026-12-18 00:00:00
VERSION        : 10.2.14
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-12-15 - 10.2.14: CRP-410 initial; 2026-12-18 home page gets the script and the Refresh id, no Back.
================================================================================
*/

package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func withRegistry(t *testing.T, body string) func() {
	t.Helper()
	dir := t.TempDir()
	path := filepath.Join(dir, "standard_displays.json")
	if err := os.WriteFile(path, []byte(body), 0o644); err != nil {
		t.Fatalf("write registry: %v", err)
	}
	old := registryPathFn
	registryPathFn = func() string { return path }
	registryMu.Lock()
	registryCache = nil
	registryMu.Unlock()
	return func() {
		registryPathFn = old
		registryMu.Lock()
		registryCache = nil
		registryMu.Unlock()
	}
}

const testRegistry = `{"displays": [
 {"display_id": "home", "artifact_path": "LCM_Inventory/data/artifacts/SHOW_HOME.html", "routes": ["/home"], "renderable": true, "back_url": null},
 {"display_id": "tool_intents", "artifact_path": "LCM_Inventory/data/artifacts/SHOW_TOOL_INTENTS.html", "routes": ["/tool_intents", "/intents"], "display_aliases": ["intents"], "parent_display_id": "tools", "renderable": true, "back_url": "/tools"},
 {"display_id": "evil", "artifact_path": "../outside.html", "routes": ["/evil"], "renderable": true, "back_url": "/home#X"}
]}`

func TestRegistryLookup(t *testing.T) {
	defer withRegistry(t, testRegistry)()
	if e := lookupDisplayByRoute("/Intents/"); e == nil || e.DisplayID != "tool_intents" {
		t.Fatalf("route lookup: %+v", e)
	}
	if e := lookupDisplayByID("intents"); e == nil || e.DisplayID != "tool_intents" {
		t.Fatalf("alias lookup: %+v", e)
	}
	if lookupDisplayByRoute("/") != nil || lookupDisplayByRoute("/nothing") != nil {
		t.Fatal("unregistered route resolved")
	}
}

func TestArtifactStaysInsideRoot(t *testing.T) {
	defer withRegistry(t, testRegistry)()
	root := t.TempDir()
	if got := displayArtifactFile(root, lookupDisplayByID("evil")); got != "" {
		t.Fatalf("path outside the root accepted: %s", got)
	}
	if got := displayArtifactFile(root, lookupDisplayByID("home")); !strings.HasSuffix(got, "SHOW_HOME.html") {
		t.Fatalf("home artifact: %s", got)
	}
}

func TestInjectDisplayNav(t *testing.T) {
	defer withRegistry(t, testRegistry)()
	out := injectDisplayNav("<html><head><title>x</title></head></html>", lookupDisplayByID("tool_intents"))
	if !strings.Contains(out, `<meta name="lcm-display-parent" content="/tools">`) || !strings.Contains(out, "/assets/lcm-display-nav.js") {
		t.Fatalf("nav not injected: %s", out)
	}
	if !strings.Contains(out, `<meta name="lcm-display-refresh-id" content="tool_intents">`) {
		t.Fatalf("refresh id not injected: %s", out)
	}
	home := injectDisplayNav("<head>", lookupDisplayByID("home"))
	if strings.Contains(home, "lcm-display-parent") {
		t.Fatal("home page must not get a Back")
	}
	if !strings.Contains(home, "/assets/lcm-display-nav.js") || !strings.Contains(home, `content="home"`) {
		t.Fatalf("home page needs the Refresh: %s", home)
	}
}

func TestRootServesHomeOnlyToBrowsers(t *testing.T) {
	defer withRegistry(t, testRegistry)()
	rec := httptest.NewRecorder()
	req := httptest.NewRequest(http.MethodGet, "/", nil)
	handleStatusOrPing(rec, req)
	if !strings.Contains(rec.Header().Get("Content-Type"), "json") {
		t.Fatalf("status client got %q", rec.Header().Get("Content-Type"))
	}
	rec = httptest.NewRecorder()
	req = httptest.NewRequest(http.MethodGet, "/", nil)
	req.Header.Set("Accept", "text/html,application/xhtml+xml")
	handleStatusOrPing(rec, req)
	if strings.Contains(rec.Header().Get("Content-Type"), "json") && rec.Code == http.StatusOK && strings.Contains(rec.Body.String(), "ONLINE") {
		t.Fatal("browser got the status JSON instead of the home page")
	}
}
