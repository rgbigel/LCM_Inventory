/*
================================================================================
FILE NAME      : consent.go
PACKAGE        : main
DESCRIPTION    : One-time elevation on request: dialog, Windows prompt, consent of an elevated helper.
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

// CRP-511 G1, G2: the daemon starts a non-elevated helper (do.exe consent) on the desktop; it shows the dialog and starts
// itself elevated (runas). The elevated instance posts the consent; the daemon accepts it only from an elevated process
// and then runs the command itself, so output returns as usual. A refused command is not offered again for one
// minute. The script must be unchanged between dialog and run.
// Caveats: a catalogued script may be kept permanently (grants.go); agents need activation for dialog and use.

package main

import (
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"strings"
	"sync"
	"syscall"
	"time"
	"unsafe"
)

const consentWait = 5 * time.Minute

// refusalPause only stops a caller from asking again at once; a later request is offered again (operator 2026-12-31).
var refusalPause = time.Minute

type consentOffer struct {
	Command string `json:"command"`
	Caller  string `json:"caller"`
	Script  string `json:"script"`
	Hash    string `json:"hash"`
	CanKeep bool   `json:"canKeep"`
	Text    string `json:"text,omitempty"` // CRP-532: a plain question instead of the elevation text
	keep    bool
	answer  chan bool
}

var (
	consentLock    sync.Mutex
	consentPending = map[string]*consentOffer{}
	consentRefused = map[string]time.Time{}
)

// commandScript returns the existing script file the command runs, or "".
func commandScript(cmdStr, gitRoot string) string {
	run, err := elevatedInvocation(cmdStr, gitRoot)
	if err != nil {
		return ""
	}
	if info, errStat := os.Stat(run.Path); errStat != nil || info.IsDir() {
		return ""
	}
	return run.Path
}

func fileHash(path string) string {
	data, err := os.ReadFile(path)
	if err != nil {
		return ""
	}
	sum := sha256.Sum256(data)
	return hex.EncodeToString(sum[:])
}

// consentPossible reports whether a refused request may be offered to the operator, else why not.
func consentPossible(req elevationRequest, askedElevated, daemonElevated bool, script string) (bool, string) {
	switch {
	case !askedElevated:
		return false, "elevation not asked"
	case !req.Authenticated:
		return false, "unauthenticated caller"
	case isCompositeCommand(req.Command):
		return false, "composite command"
	case script == "":
		return false, "the command names no script file"
	case !daemonElevated:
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

// startConsentHelper is replaced by the unit tests.
var startConsentHelper = func(nonce, gitRoot string) error {
	self, err := os.Executable()
	if err != nil {
		return err
	}
	_, _, _, err = startUnelevated(self, []string{"consent", "-nonce", nonce}, gitRoot, createNoWindow, false, 0)
	return err
}

// requestConsent asks the operator and reports whether the command may run elevated once.
func requestConsent(cmdStr, caller, script string, gitRoot string, wait time.Duration) (bool, string) {
	hash := fileHash(script)
	consentLock.Lock()
	refused := time.Since(consentRefused[cmdStr]) < refusalPause
	consentLock.Unlock()
	if refused {
		return false, "the operator refused this command less than a minute ago"
	}
	buf := make([]byte, 16)
	if _, err := rand.Read(buf); err != nil {
		return false, "no request id: " + err.Error()
	}
	nonce := hex.EncodeToString(buf)
	key := normalizeAtomPath(script, gitRoot)
	_, catalogued := loadPolicy(gitRoot).Tools[key]
	offer := &consentOffer{Command: cmdStr, Caller: caller, Script: script, Hash: hash, CanKeep: catalogued && key != permissionScript, answer: make(chan bool, 1)}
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
			consentLock.Lock()
			consentRefused[cmdStr] = time.Now()
			consentLock.Unlock()
			return false, "refused by the operator"
		}
		if fileHash(script) != hash {
			return false, "the script changed while the operator decided"
		}
		if offer.keep && offer.CanKeep {
			if err := runElevationTool("grant", "--script", key, "--sha256", hash); err != nil {
				return true, "operator consent, one-time; the permission was not kept: " + err.Error()
			}
			return true, "operator consent, permission kept (file " + hash[:min(12, len(hash))] + ")"
		}
		return true, "operator consent, one-time (file " + hash[:min(12, len(hash))] + ")"
	case <-time.After(wait):
		return false, "no answer from the operator"
	}
}

// processElevated reports whether the process pid runs with an elevated token. Replaced by the unit tests.
var processElevated = func(pid uint32) bool {
	h, err := syscall.OpenProcess(0x1000, false, pid) // PROCESS_QUERY_LIMITED_INFORMATION
	if err != nil {
		return false
	}
	defer func() { _ = syscall.CloseHandle(h) }()
	var tok syscall.Token
	if err := syscall.OpenProcessToken(h, syscall.TOKEN_QUERY, &tok); err != nil {
		return false
	}
	defer func() { _ = tok.Close() }()
	var value, n uint32
	if err := syscall.GetTokenInformation(tok, 20, (*byte)(unsafe.Pointer(&value)), 4, &n); err != nil { // TokenElevation
		return false
	}
	return value != 0
}

// handleConsent serves the helper: GET returns the offer, POST answers it. A yes needs an elevated caller.
func handleConsent(w http.ResponseWriter, r *http.Request) {
	if !hasValidKey(r) {
		writeJSON(w, http.StatusUnauthorized, map[string]string{"error": "daemon key required"})
		return
	}
	nonce := r.URL.Query().Get("nonce")
	consentLock.Lock()
	offer := consentPending[nonce]
	consentLock.Unlock()
	if offer == nil {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "no such request"})
		return
	}
	if r.Method == http.MethodGet {
		writeJSON(w, http.StatusOK, offer)
		return
	}
	yes := r.URL.Query().Get("answer") == "yes"
	if yes {
		chain, err := callerChainFn(r.RemoteAddr, daemonPort)
		if err != nil || len(chain) == 0 || !processElevated(chain[0].PID) {
			writeJSON(w, http.StatusForbidden, map[string]string{"error": "consent only from an elevated process"})
			return
		}
	}
	if yes && r.URL.Query().Get("keep") == "yes" {
		offer.keep = true // written before the send, read after the receive
	}
	select {
	case offer.answer <- yes:
	default:
	}
	writeJSON(w, http.StatusOK, map[string]string{"status": "recorded"})
}

func consentCall(method, nonce, answer string) ([]byte, int, error) {
	target := fmt.Sprintf("http://127.0.0.1:%d/api/elevation/consent?nonce=%s", GetDaemonPort(), url.QueryEscape(nonce))
	if answer != "" {
		target += "&answer=" + answer
	}
	req, err := http.NewRequest(method, target, strings.NewReader("{}"))
	if err != nil {
		return nil, 0, err
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set(keyHeader, readClientKey())
	resp, err := (&http.Client{Timeout: 10 * time.Second}).Do(req)
	if err != nil {
		return nil, 0, err
	}
	defer func() { _ = resp.Body.Close() }()
	body, err := io.ReadAll(resp.Body)
	return body, resp.StatusCode, err
}

// startElevatedSelf raises the Windows elevation prompt for "do.exe consent ... -granted".
func startElevatedSelf(args string) bool {
	self, err := os.Executable()
	if err != nil {
		return false
	}
	verb, _ := syscall.UTF16PtrFromString("runas")
	file, errFile := syscall.UTF16PtrFromString(self)
	params, errArgs := syscall.UTF16PtrFromString(args)
	if errFile != nil || errArgs != nil {
		return false
	}
	shellExecute := syscall.NewLazyDLL("shell32.dll").NewProc("ShellExecuteW")
	result, _, _ := shellExecute.Call(0, uintptr(unsafe.Pointer(verb)), uintptr(unsafe.Pointer(file)),
		uintptr(unsafe.Pointer(params)), 0, 7) // SW_SHOWMINNOACTIVE: the console stays out of the way, the dialog shows
	return result > 32
}

// RunConsentHelper is "do consent -nonce <id> [-granted]", started by the daemon.
func RunConsentHelper(args []string) int {
	nonce, granted := "", false
	for i := 0; i < len(args); i++ {
		switch args[i] {
		case "-nonce":
			if i+1 < len(args) {
				nonce = args[i+1]
				i++
			}
		case "-granted":
			granted = true
		}
	}
	if granted { // this instance passed the Windows prompt
		answer := "yes"
		body, status, err := consentCall(http.MethodGet, nonce, "")
		var offer consentOffer
		if err == nil && status == http.StatusOK && json.Unmarshal(body, &offer) == nil && offer.CanKeep &&
			askStop("LCM DO: keep the permission?", fmt.Sprintf("Elevation granted.\n\nAllow this permanently?\n\n%s\nfile version %s\n\nAfter a change of the file you are asked again. No: this one run only.", offer.Script, offer.Hash[:min(12, len(offer.Hash))])) {
			answer = "yes&keep=yes"
		}
		if _, status, err := consentCall(http.MethodPost, nonce, answer); err != nil || status != http.StatusOK {
			return 1
		}
		return 0
	}
	body, status, err := consentCall(http.MethodGet, nonce, "")
	var offer consentOffer
	if err != nil || status != http.StatusOK || json.Unmarshal(body, &offer) != nil {
		return 1
	}
	text := fmt.Sprintf("DO has no permission to run this command elevated.\n\nCommand: %s\n\nCalled by (observed): %s\n\n"+
		"Script: %s\nFile version: %s\n\nIt gets full administrator rights, not limited by LCM. This is for this one run.\n\n"+
		"Continue to the Windows prompt?", offer.Command, offer.Caller, offer.Script, offer.Hash[:min(12, len(offer.Hash))])
	title := "LCM DO: elevation requested"
	if offer.Text != "" {
		title = "LCM: your confirmation"
		text = fmt.Sprintf("%s\n\nAsked by the %s.\n\nContinue to the Windows prompt?", offer.Text, offer.Caller)
	}
	if !askStop(title, text) || !startElevatedSelf("consent -nonce "+nonce+" -granted") {
		_, _, _ = consentCall(http.MethodPost, nonce, "no")
		return 1
	}
	return 0
}
