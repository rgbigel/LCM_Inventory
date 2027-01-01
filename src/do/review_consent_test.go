/*
================================================================================
FILE NAME      : review_consent_test.go
PACKAGE        : main
DESCRIPTION    : POST /review/act runs the lifecycle tool only after the operator said yes.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2027-01-01 13:00:00
LAST MODIFIED  : 2027-01-01 13:00:00
VERSION        : 11.0.0
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2027-01-01 13:00:00 - 11.0.0: CRP-532.
================================================================================
*/

package main

import (
	"context"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestReviewActRunsOnlyAfterConsent(t *testing.T) {
	withoutActionLog(t)
	oldHelper, oldRunner, oldPossible := startConsentHelper, reviewRunner, reviewPossible
	t.Cleanup(func() { startConsentHelper, reviewRunner, reviewPossible = oldHelper, oldRunner, oldPossible })
	reviewPossible = func() (bool, string) { return true, "" }
	var ran []string
	reviewRunner = func(command string) (int, string, string, error) {
		ran = append(ran, command)
		return 0, "", "", nil
	}
	answer := false
	startConsentHelper = func(nonce, gitRoot string) error {
		consentLock.Lock()
		defer consentLock.Unlock()
		consentPending[nonce].answer <- answer
		return nil
	}
	call := func(body string, authenticated bool) int {
		rec := httptest.NewRecorder()
		r := httptest.NewRequest(http.MethodPost, "/review/act", strings.NewReader(body))
		handleReviewAct(rec, r.WithContext(context.WithValue(r.Context(), authContextKey{}, authenticated)))
		return rec.Code
	}
	if code := call(`{"action":"accept","target":"CRP-1"}`, false); code != http.StatusUnauthorized {
		t.Errorf("no key: %d", code)
	}
	if code := call(`{"action":"accept","target":"CRP-1"}`, true); code != http.StatusForbidden || len(ran) != 0 {
		t.Errorf("refused: %d ran %v", code, ran)
	}
	if code := call(`{"action":"accept","target":"x'; calc"}`, true); code != http.StatusBadRequest {
		t.Errorf("bad target: %d", code)
	}
	answer = true
	if code := call(`{"action":"delete","target":"CRP-1"}`, true); code != http.StatusOK || len(ran) != 1 || !strings.Contains(ran[0], "withdraw 'CRP-1'") {
		t.Errorf("confirmed: %d ran %v", code, ran)
	}
}

func TestReviewConfirmAsksOnlyForAgents(t *testing.T) {
	withoutActionLog(t)
	oldHelper, oldAgents, oldPossible := startConsentHelper, agentsOnChain, reviewPossible
	t.Cleanup(func() { startConsentHelper, agentsOnChain, reviewPossible = oldHelper, oldAgents, oldPossible })
	reviewPossible = func() (bool, string) { return true, "" }
	asked := 0
	startConsentHelper = func(nonce, gitRoot string) error {
		asked++
		consentLock.Lock()
		defer consentLock.Unlock()
		consentPending[nonce].answer <- false
		return nil
	}
	call := func() int {
		rec := httptest.NewRecorder()
		r := httptest.NewRequest(http.MethodPost, "/review/confirm", strings.NewReader(`{"text":"Complete CRP-1"}`))
		handleReviewConfirm(rec, r.WithContext(context.WithValue(r.Context(), authContextKey{}, true)))
		return rec.Code
	}
	agentsOnChain = func(string, string) ([]string, error) { return nil, nil }
	if code := call(); code != http.StatusOK || asked != 0 {
		t.Errorf("operator shell: %d asked %d", code, asked)
	}
	agentsOnChain = func(string, string) ([]string, error) { return []string{"agent"}, nil }
	if code := call(); code != http.StatusForbidden || asked != 1 {
		t.Errorf("agent refused: %d asked %d", code, asked)
	}
}