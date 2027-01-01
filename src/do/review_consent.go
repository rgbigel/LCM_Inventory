/*
================================================================================
FILE NAME      : review_consent.go
PACKAGE        : main
DESCRIPTION    : Accept, withdraw and publish asked by the review table page: the daemon asks the operator through
                 the consent helper (dialog and Windows elevation prompt) and then runs the lifecycle tool itself.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2027-01-01 13:00:00
LAST MODIFIED  : 2027-01-01 13:00:00
VERSION        : 11.0.0
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2027-01-01 13:00:00 - 11.0.0: CRP-532 POST /review/act.
================================================================================
*/

package main

import (
	"crypto/rand"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

var reviewItem = regexp.MustCompile(`^(CRP|BUG)-[0-9]{1,6}(,(CRP|BUG)-[0-9]{1,6}){0,49}$`) // a list: one question for all

var reviewRepos = regexp.MustCompile(`^[A-Za-z0-9_]{1,64}(,[A-Za-z0-9_]{1,64})*$`)

// reviewVerbs maps what the page may ask to the lifecycle word; "delete" is withdraw, no file is removed.
var reviewVerbs = map[string]string{"accept": "complete", "delete": "withdraw", "publish": "publish"}

const reviewWait = 3 * time.Minute

// reviewPossible reports whether the operator can be asked on this machine, else why not.
var reviewPossible = func() (bool, string) {
	switch {
	case !ownTokenElevated():
		return false, "the daemon is not elevated"
	case inSandbox():
		return false, "sandbox"
	case !desktopPresent():
		return false, "nobody at the screen"
	}
	if admin, err := userIsAdmin(); err != nil || !admin {
		return false, "the user is not an administrator"
	}
	return true, ""
}

// reviewRunner runs the lifecycle tool; replaced in tests.
var reviewRunner = func(command string) (int, string, string, error) {
	return runGovernedTool(command, 10*time.Minute)
}

// confirmByOperator offers the text to the operator; true only after a yes from the elevated consent helper.
func confirmByOperator(text, gitRoot string, wait time.Duration) (bool, string) {
	buf := make([]byte, 16)
	if _, err := rand.Read(buf); err != nil {
		return false, "no request id: " + err.Error()
	}
	nonce := hex.EncodeToString(buf)
	offer := &consentOffer{Command: text, Caller: "review table page", Text: text, answer: make(chan bool, 1)}
	consentLock.Lock()
	consentPending[nonce] = offer
	consentLock.Unlock()
	defer func() {
		consentLock.Lock()
		delete(consentPending, nonce)
		consentLock.Unlock()
	}()
	if err := startConsentHelper(nonce, gitRoot); err != nil {
		return false, "dialog not started: " + err.Error()
	}
	select {
	case yes := <-offer.answer:
		if !yes {
			return false, "refused by the operator"
		}
		return true, ""
	case <-time.After(wait):
		return false, "no answer from the operator"
	}
}

// agentsOnChain names the AI agents among the processes behind a request; replaced in tests.
var agentsOnChain = func(remoteAddr, gitRoot string) (uint32, []string, error) {
	chain, err := callerChainFn(remoteAddr, daemonPort)
	if err != nil {
		return 0, nil, err
	}
	agents := loadPolicy(gitRoot).Agents
	names, _, _ := agentRights(chain, agents)
	for _, process := range chain { // the nearest agent process: the chat that asks
		if one, _, _ := agentRights([]callerProcess{process}, agents); len(one) > 0 {
			return process.PID, names, nil
		}
	}
	return 0, names, nil
}

// handleReviewConfirm serves POST /review/confirm {text} (CRP-535): a caller without an AI agent on its chain is the
// operator; with one the operator is asked. An unreadable chain counts as an agent.
func handleReviewConfirm(w http.ResponseWriter, r *http.Request) {
	fail := func(code int, message string) {
		writeJSON(w, code, map[string]string{"status": "ERROR", "error": message})
	}
	if r.Method != http.MethodPost || !isAuthenticated(r) {
		fail(http.StatusUnauthorized, "a POST with the daemon key is required")
		return
	}
	body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 4096))
	var request struct {
		Text string `json:"text"`
	}
	if err != nil || json.Unmarshal(body, &request) != nil || strings.TrimSpace(request.Text) == "" {
		fail(http.StatusBadRequest, "a text is required")
		return
	}
	gitRoot := GetGitRoot()
	agent, names, err := agentsOnChain(r.RemoteAddr, gitRoot)
	if err == nil && len(names) == 0 {
		writeJSON(w, http.StatusOK, map[string]string{"status": "OK", "by": "operator shell"})
		return
	}
	if end, covered := ticketFor(agent); covered && err == nil && agent != 0 { // CRP-540
		logRoute(r, "confirm "+request.Text, 0, "COMPLETED", "session ticket until "+end.Format("15:04:05"), "", time.Now())
		writeJSON(w, http.StatusOK, map[string]string{"status": "OK", "by": "session ticket"})
		return
	}
	if possible, why := reviewPossible(); !possible {
		fail(http.StatusForbidden, why)
		return
	}
	start := time.Now()
	yes, why := confirmByOperator(fmt.Sprintf("%s\n\nAn AI agent asks: %s", request.Text, strings.Join(names, ", ")), gitRoot, reviewWait)
	if !yes {
		logRoute(r, "confirm "+request.Text, 1, "REFUSED", "", why, start)
		fail(http.StatusForbidden, why)
		return
	}
	logRoute(r, "confirm "+request.Text, 0, "COMPLETED", "", "", start)
	writeJSON(w, http.StatusOK, map[string]string{"status": "OK", "by": "operator dialog"})
}

// handleReviewAct serves POST /review/act {action: accept|delete|publish, target: CRP-n}.
func handleReviewAct(w http.ResponseWriter, r *http.Request) {
	fail := func(code int, message string) {
		writeJSON(w, code, map[string]string{"status": "ERROR", "error": message + "; nothing was changed"})
	}
	if r.Method != http.MethodPost {
		fail(http.StatusMethodNotAllowed, "method not allowed")
		return
	}
	if !isAuthenticated(r) {
		fail(http.StatusUnauthorized, "the daemon key is required")
		return
	}
	body, err := io.ReadAll(http.MaxBytesReader(w, r.Body, 4096))
	var request struct {
		Action string `json:"action"`
		Target string `json:"target"`
	}
	if err != nil || json.Unmarshal(body, &request) != nil {
		fail(http.StatusBadRequest, "invalid JSON body")
		return
	}
	verb, known := reviewVerbs[request.Action]
	valid := reviewItem.MatchString(request.Target)
	if verb == "publish" {
		valid = request.Target == "" || reviewRepos.MatchString(request.Target)
	}
	if !known || !valid {
		fail(http.StatusBadRequest, "accept or delete need one CRP or BUG, else publish")
		return
	}
	agent, _, errChain := agentsOnChain(r.RemoteAddr, GetGitRoot()) // CRP-540
	_, covered := ticketFor(agent)
	covered = covered && errChain == nil
	if possible, why := reviewPossible(); !covered && !possible {
		fail(http.StatusForbidden, why)
		return
	}
	gitRoot := GetGitRoot()
	inventory := filepath.Join(gitRoot, "LCM_Inventory", "tools")
	command := "& " + psQuote(filepath.Join(inventory, "Invoke-ProposalAction.ps1")) + " " + verb + " " + psQuote(request.Target)
	text := fmt.Sprintf("%s %s", strings.ToUpper(verb[:1])+verb[1:], request.Target)
	if verb == "publish" {
		command = "& " + psQuote(filepath.Join(inventory, "Invoke-LCM_Push.ps1"))
		text = "Publish: every repository that is ahead leaves this computer"
		if request.Target != "" {
			command += " -Repositories " + strings.ReplaceAll(request.Target, ",", ",") // names checked above
			text = "Publish: " + request.Target + " leave this computer"
		}
	}
	start := time.Now()
	if !covered {
		if yes, why := confirmByOperator(text, gitRoot, reviewWait); !yes {
			logRoute(r, "review "+text, 1, "REFUSED", "", why, start)
			fail(http.StatusForbidden, why)
			return
		}
	}
	code, stdout, stderr, runErr := reviewRunner(command)
	if runErr != nil || code != 0 {
		logRoute(r, "review "+text, code, "ERROR", stdout, stderr, start)
		writeJSON(w, http.StatusInternalServerError, map[string]string{"status": "ERROR",
			"error": "confirmed, but the tool failed: " + strings.TrimSpace(stderr)})
		return
	}
	logRoute(r, "review "+text, 0, "COMPLETED", stdout, stderr, start)
	writeJSON(w, http.StatusOK, map[string]string{"status": "OK", "message": text + ": done"})
}
