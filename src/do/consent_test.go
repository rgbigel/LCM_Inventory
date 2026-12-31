/*
================================================================================
FILE NAME      : consent_test.go
PACKAGE        : main
DESCRIPTION    : Tests of consent.go.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-31 19:52:46
LAST MODIFIED  : 2026-12-31 19:52:46
VERSION        : 11.0.3
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-31 19:52:46 - 11.0.3: CRP-511 part 1, one-time elevation on request.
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

func answerFirstOffer(t *testing.T, yes bool, before func()) {
	t.Helper()
	old := startConsentHelper
	t.Cleanup(func() { startConsentHelper = old })
	startConsentHelper = func(nonce, _ string) error {
		consentLock.Lock()
		offer := consentPending[nonce]
		consentLock.Unlock()
		if before != nil {
			before()
		}
		offer.answer <- yes
		return nil
	}
}

func scriptFile(t *testing.T) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "a.ps1")
	if err := os.WriteFile(path, []byte("one"), 0o600); err != nil {
		t.Fatal(err)
	}
	return path
}

func TestConsentGrantedOnce(t *testing.T) {
	script := scriptFile(t)
	answerFirstOffer(t, true, nil)
	if ok, why := requestConsent("pwsh -File "+script, "caller", script, "", time.Second); !ok {
		t.Fatal(why)
	}
}

func TestConsentRefusalIsNotAskedAgain(t *testing.T) {
	script := scriptFile(t)
	command := "pwsh -File " + script
	answerFirstOffer(t, false, nil)
	if ok, _ := requestConsent(command, "caller", script, "", time.Second); ok {
		t.Fatal("refusal granted")
	}
	startConsentHelper = func(string, string) error { t.Fatal("asked again"); return nil }
	if ok, _ := requestConsent(command, "caller", script, "", time.Second); ok {
		t.Fatal("granted after refusal")
	}
	oldPause := refusalPause
	t.Cleanup(func() { refusalPause = oldPause })
	refusalPause = 0
	answerFirstOffer(t, true, nil)
	if ok, why := requestConsent(command, "caller", script, "", time.Second); !ok {
		t.Fatal("not offered again later: " + why)
	}
}

func TestConsentRefusedWhenScriptChanges(t *testing.T) {
	script := scriptFile(t)
	answerFirstOffer(t, true, func() { _ = os.WriteFile(script, []byte("two"), 0o600) })
	if ok, _ := requestConsent("pwsh -File "+script, "caller", script, "", time.Second); ok {
		t.Fatal("changed script granted")
	}
}

func TestConsentYesNeedsElevatedCaller(t *testing.T) {
	oldKey, oldChain, oldElevated := daemonKey, callerChainFn, processElevated
	t.Cleanup(func() { daemonKey, callerChainFn, processElevated = oldKey, oldChain, oldElevated })
	daemonKey = "k"
	callerChainFn = func(string, int) ([]callerProcess, error) { return []callerProcess{{PID: 1}}, nil }
	offer := &consentOffer{answer: make(chan bool, 1)}
	consentLock.Lock()
	consentPending["n"] = offer
	consentLock.Unlock()
	t.Cleanup(func() { consentLock.Lock(); delete(consentPending, "n"); consentLock.Unlock() })
	for _, elevated := range []bool{false, true} {
		processElevated = func(uint32) bool { return elevated }
		request := httptest.NewRequest(http.MethodPost, "/api/elevation/consent?nonce=n&answer=yes", nil)
		request.Header.Set(keyHeader, "k")
		response := httptest.NewRecorder()
		handleConsent(response, request)
		want := http.StatusForbidden
		if elevated {
			want = http.StatusOK
		}
		if response.Code != want {
			t.Fatalf("elevated=%t: status %d", elevated, response.Code)
		}
	}
}

func TestConsentOfferedOnlyToAdministratorAtTheScreen(t *testing.T) {
	oldAdmin, oldDesktop := userIsAdmin, desktopPresent
	t.Cleanup(func() { userIsAdmin, desktopPresent = oldAdmin, oldDesktop })
	request := elevationRequest{Command: "pwsh -File a.ps1", Authenticated: true, AskedElevated: true}
	for _, c := range []struct{ admin, desktop, daemonElevated, want bool }{
		{true, true, true, true},
		{false, true, true, false},
		{true, false, true, false},
		{true, true, false, false},
	} {
		userIsAdmin = func() (bool, error) { return c.admin, nil }
		desktopPresent = func() bool { return c.desktop }
		if got, why := consentPossible(request, true, c.daemonElevated, "a.ps1"); got != c.want {
			t.Fatalf("%+v: %t (%s)", c, got, why)
		}
	}
}
