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
	"time"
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
	agentsOnChain = func(string, string) (uint32, []string, error) { return 0, nil, nil }
	if code := call(); code != http.StatusOK || asked != 0 {
		t.Errorf("operator shell: %d asked %d", code, asked)
	}
	agentsOnChain = func(string, string) (uint32, []string, error) { return 7, []string{"agent"}, nil }
	if code := call(); code != http.StatusForbidden || asked != 1 {
		t.Errorf("agent refused: %d asked %d", code, asked)
	}
}
func TestTicketReplacesTheQuestion(t *testing.T) {
	withoutActionLog(t)
	oldHelper, oldRunner, oldPossible, oldAgents := startConsentHelper, reviewRunner, reviewPossible, agentsOnChain
	t.Cleanup(func() {
		startConsentHelper, reviewRunner, reviewPossible, agentsOnChain = oldHelper, oldRunner, oldPossible, oldAgents
		setTicket(time.Time{}, 0)
	})
	reviewPossible = func() (bool, string) { return true, "" }
	reviewRunner = func(string) (int, string, string, error) { return 0, "", "", nil }
	agentsOnChain = func(string, string) (uint32, []string, error) { return 7, []string{"agent"}, nil }
	asked, answer := 0, false
	startConsentHelper = func(nonce, gitRoot string) error {
		asked++
		consentLock.Lock()
		defer consentLock.Unlock()
		consentPending[nonce].answer <- answer
		return nil
	}
	call := func(handler http.HandlerFunc, body string) int {
		rec := httptest.NewRecorder()
		r := httptest.NewRequest(http.MethodPost, "/x", strings.NewReader(body))
		handler(rec, r.WithContext(context.WithValue(r.Context(), authContextKey{}, true)))
		return rec.Code
	}
	if code := call(handleReviewTicket, `{"action":"start"}`); code != http.StatusForbidden || ticketValid() {
		t.Errorf("refused ticket: %d", code)
	}
	answer = true
	if code := call(handleReviewTicket, `{"action":"start"}`); code != http.StatusOK || !ticketValid() {
		t.Errorf("ticket: %d", code)
	}
	asked, answer = 0, false
	if call(handleReviewConfirm, `{"text":"Complete CRP-1"}`) != http.StatusOK || call(handleReviewAct, `{"action":"publish","target":""}`) != http.StatusOK || asked != 0 {
		t.Errorf("with a ticket: asked %d", asked)
	}
	agentsOnChain = func(string, string) (uint32, []string, error) { return 8, []string{"other"}, nil }
	if code := call(handleReviewConfirm, `{"text":"Complete CRP-1"}`); code != http.StatusForbidden || asked != 1 {
		t.Errorf("another agent: %d asked %d", code, asked)
	}
	asked = 0
	agentsOnChain = func(string, string) (uint32, []string, error) { return 7, []string{"agent"}, nil }
	call(handleReviewTicket, `{"action":"end"}`)
	if code := call(handleReviewConfirm, `{"text":"Complete CRP-1"}`); code != http.StatusForbidden || asked != 1 {
		t.Errorf("after the end: %d asked %d", code, asked)
	}
}
func ticketValid() bool {
	until, _ := ticketEnd()
	return !until.IsZero()
}

func TestLockEndsTheTicket(t *testing.T) {
	withoutActionLog(t)
	old := sessionLocked
	t.Cleanup(func() { sessionLocked = old; setTicket(time.Time{}, 0) })
	sessionLocked = func() bool { return false }
	setTicket(time.Now().Add(time.Hour), 7)
	if _, covered := ticketFor(7); !covered {
		t.Fatal("unlocked session: not covered")
	}
	sessionLocked = func() bool { return true }
	if _, covered := ticketFor(7); covered || ticketValid() {
		t.Error("locked session: the ticket stayed")
	}
}

func TestSessionLockStateIsReadable(t *testing.T) {
	flags, err := sessionFlags()
	t.Logf("session flags %d (0 locked, 1 unlocked), %v", flags, err)
	if err == nil && flags != 0 && flags != 1 && flags != -1 {
		t.Errorf("unexpected session flags %d", flags)
	}
}