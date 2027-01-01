/*
================================================================================
FILE NAME      : review_ticket.go
PACKAGE        : main
DESCRIPTION    : The operator's session ticket for accept, publish and delete: granted by the consent dialog and the
                 Windows prompt, held only in the memory of the daemon, valid at most 12 hours. A ticket asked by an
                 AI agent is bound to that agent process; one asked from the page covers no agent.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2027-01-01 17:00:00
LAST MODIFIED  : 2027-01-01 17:00:00
VERSION        : 11.0.0
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2027-01-01 17:00:00 - 11.0.0: CRP-540 POST /review/ticket (operator 2027-01-01: accept, publish and delete, 12 h).
================================================================================
*/

package main

import (
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"sync"
	"time"
)

const ticketLife = 12 * time.Hour

var (
	ticketLock  sync.Mutex
	ticketUntil time.Time
	ticketAgent uint32 // process of the agent the ticket is bound to; 0: no agent
)

// ticketEnd reports the end of the valid ticket, else the zero time, and the agent process it is bound to.
func ticketEnd() (time.Time, uint32) {
	ticketLock.Lock()
	defer ticketLock.Unlock()
	if time.Now().Round(0).Before(ticketUntil) { // wall clock: time asleep counts
		return ticketUntil, ticketAgent
	}
	return time.Time{}, 0
}

// ticketFor reports whether the ticket covers a caller: no agent on its chain (agent 0), or the bound agent.
func ticketFor(agent uint32) (time.Time, bool) {
	endTicketWhenLocked()
	until, bound := ticketEnd()
	return until, !until.IsZero() && (agent == 0 || agent == bound)
}

func setTicket(until time.Time, agent uint32) {
	ticketLock.Lock()
	defer ticketLock.Unlock()
	ticketUntil, ticketAgent = until.Round(0), agent
}

// endTicketWhenLocked drops the ticket of a locked session: the next sign-in starts without one.
func endTicketWhenLocked() {
	if until, _ := ticketEnd(); !until.IsZero() && sessionLocked() {
		setTicket(time.Time{}, 0)
		actionLogSink(ActionLog{Timestamp: time.Now().Format("2006-01-02 15:04:05"), Command: "review ticket end: session locked", Status: "COMPLETED", Path: routeDaemon})
	}
}

// watchTicket looks for a lock while a ticket is valid.
func watchTicket(every time.Duration) {
	for {
		time.Sleep(every)
		if until, _ := ticketEnd(); until.IsZero() {
			return
		}
		endTicketWhenLocked()
	}
}

// handleReviewTicket serves POST /review/ticket {action: start|end|status}. Only start asks the operator.
func handleReviewTicket(w http.ResponseWriter, r *http.Request) {
	fail := func(code int, message string) {
		writeJSON(w, code, map[string]string{"status": "ERROR", "error": message})
	}
	if r.Method != http.MethodPost || !isAuthenticated(r) {
		fail(http.StatusUnauthorized, "a POST with the daemon key is required")
		return
	}
	body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 1024))
	var request struct {
		Action string `json:"action"`
	}
	if err != nil || json.Unmarshal(body, &request) != nil {
		fail(http.StatusBadRequest, "invalid JSON body")
		return
	}
	start := time.Now()
	switch request.Action {
	case "start":
		if possible, why := reviewPossible(); !possible {
			fail(http.StatusForbidden, why)
			return
		}
		agent, names, errChain := agentsOnChain(r.RemoteAddr, GetGitRoot())
		if errChain != nil {
			fail(http.StatusForbidden, "the caller cannot be identified")
			return
		}
		text := "Session ticket for your own page clicks: for 12 hours accept, withdraw and PUBLISH without asking again"
		if agent != 0 {
			text = fmt.Sprintf("Session ticket for %s (process %d): for 12 hours this chat can accept, withdraw and PUBLISH without asking you again",
				strings.Join(names, ", "), agent)
		}
		if yes, why := confirmByOperator(text, GetGitRoot(), reviewWait); !yes {
			logRoute(r, "review ticket start", 1, "REFUSED", "", why, start)
			fail(http.StatusForbidden, why)
			return
		}
		setTicket(time.Now().Add(ticketLife), agent)
		go watchTicket(3 * time.Second)
		logRoute(r, "review ticket start", 0, "COMPLETED", "", "", start)
	case "end":
		setTicket(time.Time{}, 0)
		logRoute(r, "review ticket end", 0, "COMPLETED", "", "", start)
	case "status":
	default:
		fail(http.StatusBadRequest, "start, end or status")
		return
	}
	until, scope := "", ""
	if end, agent := ticketEnd(); !end.IsZero() {
		until, scope = end.Format("2006-01-02 15:04:05"), "page"
		if agent != 0 {
			scope = "chat"
		}
	}
	writeJSON(w, http.StatusOK, map[string]string{"status": "OK", "until": until, "scope": scope})
}
