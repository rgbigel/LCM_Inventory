/*
================================================================================
FILE NAME      : auth_test.go
PACKAGE        : main
DESCRIPTION    : Tests for the CRP-343 caller key, page shim and elevation decision.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-11-17 00:00:00
LAST MODIFIED  : 2026-12-29 18:45:17
VERSION        : 11.0.0
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-11-17 - 10.2.4: CRP-343 initial tests (no live log, no key file, no daemon).
2026-12-21 - 10.2.5: BUG-421 TestElevationRefusal (-elevated with a non-elevated verdict is refused);
                     TestStartDetached (detached start of a windowless cmd.exe).
================================================================================
*/

package main

import (
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

func withKey(t *testing.T, key string) {
	t.Helper()
	old := daemonKey
	daemonKey = key
	oldLogger := denyLogger
	denyLogger = func(ActionLog) {}
	t.Cleanup(func() { daemonKey = old; denyLogger = oldLogger })
}

func runCaller(r *http.Request) (int, bool) {
	authed := false
	h := requireCaller(http.HandlerFunc(func(w http.ResponseWriter, req *http.Request) {
		authed = isAuthenticated(req)
		w.WriteHeader(http.StatusOK)
	}))
	rec := httptest.NewRecorder()
	h.ServeHTTP(rec, r)
	return rec.Code, authed
}

func TestCallerKey(t *testing.T) {
	withKey(t, "secret")
	r := httptest.NewRequest(http.MethodPost, "/execute", strings.NewReader("{}"))
	r.Header.Set(keyHeader, "secret")
	if code, authed := runCaller(r); code != 200 || !authed {
		t.Fatalf("valid key: code %d authed %t", code, authed)
	}

	r = httptest.NewRequest(http.MethodPost, "/execute", strings.NewReader("{}"))
	r.Header.Set("Origin", "http://127.0.0.1:9876")
	r.Header.Set("X-LCM-Caller", "Console")
	if code, _ := runCaller(r); code != http.StatusUnauthorized {
		t.Fatalf("browser without key with forged caller: want 401, got %d", code)
	}

	r = httptest.NewRequest(http.MethodPost, "/execute", strings.NewReader("{}"))
	r.Header.Set(keyHeader, "wrong")
	if code, _ := runCaller(r); code != http.StatusUnauthorized {
		t.Fatalf("local non-browser wrong key: want 401, got %d", code)
	}

	r = httptest.NewRequest(http.MethodPost, "/execute", strings.NewReader("{}"))
	if code, _ := runCaller(r); code != http.StatusUnauthorized {
		t.Fatalf("local non-browser without key: want 401, got %d", code)
	}

	r = httptest.NewRequest(http.MethodGet, "/status", nil)
	r.Header.Set("Origin", "http://evil.example")
	if code, _ := runCaller(r); code != 200 {
		t.Fatalf("GET must pass: %d", code)
	}
}

func TestInjectKeyScript(t *testing.T) {
	withKey(t, "abc123")
	out := injectKeyScript("<html><head><title>x</title></head><body></body></html>")
	if !strings.Contains(out, "<head><script>") && !strings.Contains(out, "<head>\n  <script>") {
		t.Fatalf("shim not directly after <head>: %s", out)
	}
	if !strings.Contains(out, "'abc123'") || !strings.Contains(out, keyHeader) {
		t.Fatalf("shim lacks key or header name")
	}
	daemonKey = ""
	if injectKeyScript("<head>") != "<head>" {
		t.Fatalf("no key must mean no shim")
	}
}

// BUG-433: the shim renews its key after a 401 and repeats the request once; the renewal pattern matches the key
// as the shim writes it.
func TestKeyShimRenewsAfter401(t *testing.T) {
	s := keyShimScript("0123abcd")
	for _, part := range []string{"var k='0123abcd'", "r.status!==401", "renew()", "location.href", "cache:'no-store'", keyHeader} {
		if !strings.Contains(s, part) {
			t.Fatalf("shim lacks %q: %s", part, s)
		}
	}
	m := regexp.MustCompile(`var k='([0-9a-f]+)'`).FindStringSubmatch(keyShimScript("feedbeef"))
	if len(m) != 2 || m[1] != "feedbeef" {
		t.Fatalf("renewal pattern does not find the key: %v", m)
	}
}

func TestStripCORS(t *testing.T) {
	rec := httptest.NewRecorder()
	rec.Header().Set("Access-Control-Allow-Origin", "*")
	stripCORS(rec)
	if rec.Header().Get("Access-Control-Allow-Origin") != "" {
		t.Fatalf("CORS header still present")
	}
}

func TestElevationDecision(t *testing.T) {
	root := `X:\Sample_Root`
	policy := map[string]string{"lcm_inventory/tools/mount-macriumlatestbaseline.ps1": "mount"}
	cases := []struct {
		cmd  string
		want bool
	}{
		{`& pwsh -File "X:\Sample_Root\LCM_Inventory\tools\Mount-MacriumLatestBaseline.ps1" -Drive F:`, true},
		{`pwsh -File LCM_Inventory\tools\Mount-MacriumLatestBaseline.ps1`, true},
		{`pwsh -File X:\Sample_Root\LCM_Inventory\tools\Invoke-MacriumDailyBcrBaseline.ps1 -ElevatedWorker`, false},
		{`whoami /groups`, false},
		{`pwsh -File C:\Elsewhere\LCM_Inventory\tools\Mount-MacriumLatestBaseline.ps1`, false},
	}
	for _, c := range cases {
		_, got := resolveElevatedAtom(c.cmd, root, policy)
		if got != c.want {
			t.Errorf("%s: want %t, got %t", c.cmd, c.want, got)
		}
	}
	if got := normalizeAtomPath(filepath.Join(root, "LCM_Inventory", "tools", "X.ps1"), root); got != "lcm_inventory/tools/x.ps1" {
		t.Errorf("normalize: %s", got)
	}
}

func TestBuildCommandLine(t *testing.T) {
	got := buildCommandLine(`C:\Program Files\PowerShell\7\pwsh.exe`, []string{"-Command", `Get-Date; "x y"`})
	if !strings.HasPrefix(got, `"C:\Program Files\PowerShell\7\pwsh.exe" -Command `) {
		t.Fatalf("command line: %s", got)
	}
}

// TestElevationDecisionCases covers every grant and deny case of CRP-427 G2.
func TestElevationDecisionCases(t *testing.T) {
	root := t.TempDir()
	dir := filepath.Join(root, "LCM_Inventory", "data", "tools")
	if err := os.MkdirAll(dir, 0o755); err != nil {
		t.Fatal(err)
	}
	pol := `{"elevated_atoms":[{"script":"T/Own.ps1","parameters":""},{"script":"T/Worker.ps1","parameters":"-ElevatedWorker"},` +
		`{"script":"T/No.ps1","parameters":""}],` +
		`"tools":{"T\\Own.ps1":1,"T\\Menu.ps1":1,"T\\No.ps1":0,"T\\Worker.ps1":1},` +
		`"allowed_atoms":{"T\\Own.ps1":["own"],"T\\Menu.ps1":["own"],"T\\Worker.ps1":["worker"],"T\\No.ps1":["no"]},` +
		`"x":0}`
	pol = strings.Replace(pol, `"parameters":""},{"script":"T/Worker.ps1"`, `"intent_keys":["own"],"parameters":""},{"script":"T/Worker.ps1"`, 1)
	pol = strings.Replace(pol, `"parameters":"-ElevatedWorker"}`, `"intent_keys":["worker"],"parameters":"-ElevatedWorker"}`, 1)
	pol = strings.Replace(pol, `{"script":"T/No.ps1","parameters":""}`, `{"script":"T/No.ps1","intent_keys":["no"],"parameters":""}`, 1)
	if err := os.WriteFile(filepath.Join(dir, "elevation_policy.json"), []byte(pol), 0o644); err != nil {
		t.Fatal(err)
	}
	oldChain, oldAdmin := callerChainFn, userIsAdmin
	defer func() { callerChainFn, userIsAdmin = oldChain, oldAdmin }()

	run := func(script string) string { return "pwsh.exe -File " + script }
	cases := []struct {
		name, caller, cmd string
		auth, admin, want bool
	}{
		{"own atom, eligible, admin", "", run("T/Own.ps1"), true, true, true},
		{"own atom, non-admin user", "", run("T/Own.ps1"), true, false, false},
		{"own atom, unauthenticated", "", run("T/Own.ps1"), false, true, false},
		{"own atom, tool not eligible", "", run("T/No.ps1"), true, true, false},
		{"listed atom, eligible caller", "T/Menu.ps1", run("T/Own.ps1"), true, true, true},
		{"unlisted atom, eligible caller", "T/Menu.ps1", run("T/Worker.ps1") + " -ElevatedWorker", true, true, false},
		{"caller not eligible", "T/No.ps1", run("T/Own.ps1"), true, true, false},
		{"switch missing", "", run("T/Worker.ps1"), true, true, false},
		{"switch present", "", run("T/Worker.ps1") + " -ElevatedWorker", true, true, true},
		{"composite", "", run("T/Own.ps1") + " ; whoami", true, true, false},
		{"no atom", "", "whoami", true, true, false},
	}
	for _, c := range cases {
		callerChainFn = func(string, int) ([]callerProcess, error) {
			// the DO client carries the command itself and must be skipped
			chain := []callerProcess{{CommandLine: `do.exe ` + c.cmd}}
			if c.caller != "" {
				chain = append(chain, callerProcess{CommandLine: "pwsh.exe -File " + c.caller})
			}
			return chain, nil
		}
		userIsAdmin = func() (bool, error) { return c.admin, nil }
		v := verifyLegalElevation(elevationRequest{Command: c.cmd, Authenticated: c.auth, AskedElevated: true}, root)
		if v.Elevate != c.want {
			t.Errorf("%s: elevate=%v, want %v (%s)", c.name, v.Elevate, c.want, v.Reason)
		}
	}
}

func TestIsCompositeCommand(t *testing.T) {
	cases := map[string]bool{
		`& pwsh -NoProfile -File 'D:\x\Set-LcmMachineRegistry.ps1' -KeyPath 'HKLM:\SOFTWARE\LCM' -Value 'a;b'`: false,
		`pwsh -File D:\x\Invoke-MacriumMountWorker.ps1 -CandidateDrives 'F;G;H;I'`:                             false,
		`& pwsh -File 'D:\x\Set-LcmMachineRegistry.ps1' -Help; whoami /groups`:                                 true,
		`pwsh -File D:\x\a.ps1 | Out-File x`:                                                                   true,
		`pwsh -File D:\x\a.ps1 && whoami`:                                                                      true,
		`pwsh -File D:\x\a.ps1 -Value "$(whoami)"`:                                                             true,
		`pwsh -File D:\x\a.ps1 > out.txt`:                                                                      true,
		"pwsh -File D:\\x\\a.ps1\nwhoami":                                                                      true,
	}
	for cmd, want := range cases {
		if got := isCompositeCommand(cmd); got != want {
			t.Errorf("%q: want %t, got %t", cmd, want, got)
		}
	}
}

// BUG-348: no handler grants cross-origin read access (only pages served by the daemon read it).
func TestNoCORSWildcard(t *testing.T) {
	for name, h := range map[string]http.HandlerFunc{
		"displays": handleDisplays, "assets": handleAssets, "snapshots": handleSnapshots,
		"page": handleDisplayPage(&displayEntry{DisplayID: "rules", ArtifactPath: "LCM_Inventory/data/artifacts/SHOW_RULES.html"}),
	} {
		rec := httptest.NewRecorder()
		h(rec, httptest.NewRequest(http.MethodGet, "/displays/none", nil))
		if v := rec.Header().Get("Access-Control-Allow-Origin"); v != "" {
			t.Errorf("%s: Access-Control-Allow-Origin = %q", name, v)
		}
	}
}

func TestElevationRefusal(t *testing.T) {
	cases := []struct {
		name    string
		asked   bool
		verdict elevationVerdict
		refused bool
	}{
		{"asked and granted", true, elevationVerdict{Elevate: true, Path: "fast", Reason: "elevated atom x"}, false},
		{"asked and denied", true, elevationVerdict{Elevate: false, Path: "slow", Reason: "no atom"}, true},
		{"not asked, non-elevated", false, elevationVerdict{Elevate: false, Path: "fast", Reason: "not an atom"}, false},
		{"not asked, atom elevated", false, elevationVerdict{Elevate: true, Path: "fast", Reason: "elevated atom x"}, false},
	}
	for _, c := range cases {
		msg, refused := elevationRefusal(c.asked, c.verdict)
		if refused != c.refused {
			t.Fatalf("%s: refused = %t, want %t", c.name, refused, c.refused)
		}
		if refused && !strings.Contains(msg, "no atom") {
			t.Fatalf("%s: message lacks the verdict reason: %s", c.name, msg)
		}
		if !refused && msg != "" {
			t.Fatalf("%s: unexpected message: %s", c.name, msg)
		}
	}
}

func TestStartDetached(t *testing.T) {
	if err := startDetached(`C:\Windows\System32\cmd.exe`, []string{"/c", "exit 0"}, t.TempDir(), createNoWindow); err != nil {
		t.Fatalf("startDetached: %v", err)
	}
	if err := startDetached(`C:\no\such\program.exe`, nil, "", createNoWindow); err == nil {
		t.Fatalf("startDetached of a missing program returned no error")
	}
}

func TestSameImage(t *testing.T) {
	self := `F:\Git_Repositories\LCM_Inventory\DoT\do.exe`
	device := `\Device\MimVolume3`
	if !sameImage(device+self[2:], self, device) || !sameImage(self, self, "") {
		t.Fatal("own binary not recognised")
	}
	if sameImage(`\Device\MimVolume4`+self[2:], self, device) || sameImage(`D:`+self[2:], self, device) {
		t.Fatal("another volume taken for the own binary")
	}
}
