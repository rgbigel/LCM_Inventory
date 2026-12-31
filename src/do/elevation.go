/*
================================================================================
FILE NAME      : elevation.go
PACKAGE        : main
DESCRIPTION    : Elevation decision (CRP-427: eligible tool, listed atom, admin user) and the
                 non-elevated launcher (decision D1 A: explorer token +
                 CreateProcessWithTokenW).
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-11-17 00:00:00
LAST MODIFIED  : 2026-12-30 18:51:05
VERSION        : 11.0.2
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-29 - 10.2.14: CRP-477: a process that is not elevated (sandbox daemon) starts its non-elevated children
                      with its own token; the daemon refuses an elevation it cannot give.
2026-11-17 - 10.2.4: CRP-343 initial implementation.
2026-12-09 - 10.2.11: CRP-358 startUnelevated registers captured runs (registerRun) so POST /abort can end them.
2026-12-21 - 10.2.12: BUG-421 elevationRefusal: a request with -elevated whose verdict is non-elevated is
                      refused; the daemon never runs a requested elevation silently non-elevated.
                      startDetached: an elevated asynchronous start gets no redirected standard handles, so an
                      interactive console (pwsh -NoExit, cmd /k) stays open (RULE-ELEV-005). A console started
                      by startDetached or startUnelevated (no capture) is brought to the foreground.
2026-12-30 18:51:05 - 11.0.2: BUG-502 a synchronous call past its timeout asks the operator instead of being stopped; stop ends the process tree.
================================================================================
Implementation Choices (CRP-343):
  - The policy is LCM_Inventory/data/tools/elevation_policy.json, generated from tools.db by
    tools/Export-LcmElevationPolicy.py (the daemon has no SQLite driver); reloaded on change.
  - Everything not elevated runs with the token of the operator's explorer.exe (medium integrity,
    Session 1 desktop). Without an explorer token the request fails; there is no silent
    elevated fallback.
Implementation Choices (CRP-427): one decision for every request (verifyLegalElevation). An elevated
  atom runs elevated only when the request is authenticated, the user of the shell is an administrator,
  and the tool is eligible (tools.admin yes) with the atom in its list. The tool is the catalogued caller
  on the process chain; without one it is the atom itself. The client's -elevated flag grants nothing.
Caveats: verified 2026-11-17 by probe: CreateProcessAsUser with the explorer token fails
  (privilege not held) and the linked token cannot be made primary; CreateProcessWithTokenW
  works and yields Medium Mandatory Level.
2026-11-19 - 10.2.7: CRP-343 segment 2: tools.admin levels 0..3 (replaced by CRP-427).
2026-12-25 - 10.2.13: CRP-427: tools.admin yes/no plus the list of permitted atoms; one decision; user-is-admin check.
================================================================================
*/

package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"sync"
	"syscall"
	"time"
	"unsafe"
)

type policyAtom struct {
	Script     string   `json:"script"`
	Executable string   `json:"executable"`
	IntentKeys []string `json:"intent_keys"`
	Parameters string   `json:"parameters"`
}

type elevationPolicy struct {
	GeneratedAt   string              `json:"generated_at"`
	ElevatedAtoms []policyAtom        `json:"elevated_atoms"`
	Tools         map[string]int      `json:"tools"`
	AllowedAtoms  map[string][]string `json:"allowed_atoms"`
	Grants        []policyGrant       `json:"operator_grants"`
	Agents        []policyAgent       `json:"agents"`
}

// toolEligible is the tools.admin value of a tool that may be granted elevation (CRP-427: 1 yes, 0 no).
const toolEligible = 1

// loadedPolicy is the normalized view of elevation_policy.json.
type loadedPolicy struct {
	Atoms   map[string]string          // normalized elevated script -> required parameter switch ("" = none)
	Tools   map[string]int             // normalized tool path -> 1 eligible, 0 not
	Allowed map[string]map[string]bool // normalized tool path -> normalized atom scripts it may call
	Grants  map[string]string          // normalized script -> sha256 of the permission the operator kept
	Agents  []policyAgent
}

func newLoadedPolicy() *loadedPolicy {
	return &loadedPolicy{Atoms: map[string]string{}, Tools: map[string]int{}, Allowed: map[string]map[string]bool{}, Grants: map[string]string{}}
}

var (
	policyLock    sync.Mutex
	policyModTime time.Time
	policyCache   *loadedPolicy
)

var atomExtensions = []string{".ps1", ".psm1", ".cmd", ".bat", ".reg", ".py"}

func normalizeAtomPath(p string, gitRoot string) string {
	p = strings.Trim(strings.TrimSpace(p), `"'`)
	if p == "" {
		return ""
	}
	if filepath.IsAbs(p) {
		if rel, err := filepath.Rel(gitRoot, p); err == nil && !strings.HasPrefix(rel, "..") {
			p = rel
		} else {
			return ""
		}
	}
	p = strings.ToLower(filepath.ToSlash(p))
	return strings.TrimPrefix(p, "./")
}

// loadPolicy returns the normalized policy, reloading it when the file changed.
func loadPolicy(gitRoot string) *loadedPolicy {
	path := filepath.Join(gitRoot, "LCM_Inventory", "data", "tools", "elevation_policy.json")
	policyLock.Lock()
	defer policyLock.Unlock()
	fi, err := os.Stat(path)
	if err != nil {
		policyCache = newLoadedPolicy()
		return policyCache
	}
	if policyCache != nil && fi.ModTime().Equal(policyModTime) {
		return policyCache
	}
	lp := newLoadedPolicy()
	if data, err := os.ReadFile(path); err == nil {
		var pol elevationPolicy
		if err := json.Unmarshal(data, &pol); err == nil {
			byIntent := map[string]string{}
			for i := range pol.ElevatedAtoms {
				a := &pol.ElevatedAtoms[i]
				if key := normalizeAtomPath(a.Script, gitRoot); key != "" {
					lp.Atoms[key] = strings.ToLower(strings.TrimSpace(a.Parameters))
					for _, ik := range a.IntentKeys {
						byIntent[strings.ToLower(ik)] = key
					}
				}
			}
			lp.Agents = pol.Agents
			for _, g := range pol.Grants {
				if key := normalizeAtomPath(g.Script, gitRoot); key != "" {
					lp.Grants[key] = g.Sha256
				}
			}
			for t, level := range pol.Tools {
				if key := normalizeAtomPath(t, gitRoot); key != "" {
					lp.Tools[key] = level
				}
			}
			for t, intents := range pol.AllowedAtoms {
				key := normalizeAtomPath(t, gitRoot)
				if key == "" {
					continue
				}
				set := map[string]bool{}
				for _, ik := range intents {
					if script, ok := byIntent[strings.ToLower(ik)]; ok {
						set[script] = true
					}
				}
				lp.Allowed[key] = set
			}
		}
	}
	policyCache = lp
	policyModTime = fi.ModTime()
	return lp
}

// namedAtoms returns the distinct elevated atoms the command names, and whether a required
// parameter switch of one of them is missing.
func namedAtoms(cmdStr string, gitRoot string, pol *loadedPolicy) ([]string, bool) {
	tokens := splitCommandLine(cmdStr)
	lowerTokens := make([]string, len(tokens))
	for i, t := range tokens {
		lowerTokens[i] = strings.ToLower(t)
	}
	seen := map[string]bool{}
	atoms := make([]string, 0, 2)
	switchMissing := false
	for _, tok := range tokens {
		lower := strings.ToLower(tok)
		for _, ext := range atomExtensions {
			if !strings.HasSuffix(lower, ext) {
				continue
			}
			key := normalizeAtomPath(tok, gitRoot)
			req, ok := pol.Atoms[key]
			if !ok || seen[key] {
				continue
			}
			seen[key] = true
			atoms = append(atoms, key)
			if req != "" {
				found := false
				for _, lt := range lowerTokens {
					if lt == req {
						found = true
					}
				}
				if !found {
					switchMissing = true
				}
			}
		}
	}
	return atoms, switchMissing
}

// resolveElevatedAtom returns the first elevated atom the command names (fast-path helper, tests).
func resolveElevatedAtom(cmdStr string, gitRoot string, policy map[string]string) (string, bool) {
	atoms, _ := namedAtoms(cmdStr, gitRoot, &loadedPolicy{Atoms: policy, Tools: map[string]int{}, Allowed: map[string]map[string]bool{}})
	if len(atoms) == 0 {
		return "", false
	}
	return atoms[0], true
}

// elevationRequest carries what the verify-legal-elevation helper needs.
type elevationRequest struct {
	Command       string
	Authenticated bool
	AskedElevated bool
	RemoteAddr    string
}

// elevationVerdict is the helper's answer (also returned by GET /api/elevation/verify).
type elevationVerdict struct {
	Elevate    bool   `json:"elevate"`
	Path       string `json:"path"`
	Reason     string `json:"reason"`
	CallerTool string `json:"callerTool,omitempty"`
	Chain      string `json:"chain,omitempty"`
}

// callerChainFn and userIsAdmin are replaced by the unit tests.
var (
	callerChainFn = callerChain
	userIsAdmin   = shellUserIsAdmin
)

// shellUserIsAdmin reports whether the user of the desktop shell is an administrator: a split UAC token
// (limited or full) or, without UAC, an elevated shell token.
func shellUserIsAdmin() (bool, error) {
	tok, err := explorerPrimaryToken()
	if err != nil {
		return false, err
	}
	defer func() { _ = tok.Close() }()
	var value, n uint32
	if err := syscall.GetTokenInformation(tok, 18, (*byte)(unsafe.Pointer(&value)), 4, &n); err != nil { // TokenElevationType
		return false, fmt.Errorf("token elevation type: %w", err)
	}
	if value != 1 { // not TokenElevationTypeDefault
		return true, nil
	}
	if err := syscall.GetTokenInformation(tok, 20, (*byte)(unsafe.Pointer(&value)), 4, &n); err != nil { // TokenElevation
		return false, fmt.Errorf("token elevation: %w", err)
	}
	return value != 0, nil
}

// verifyLegalElevation is the single elevation decision (CRP-427 G2).
func verifyLegalElevation(req elevationRequest, gitRoot string) elevationVerdict {
	pol := loadPolicy(gitRoot)
	atoms, switchMissing := namedAtoms(req.Command, gitRoot, pol)
	v := elevationVerdict{Elevate: false, Path: "decision"}
	refuse := func(why string) elevationVerdict {
		v.Reason = why + ": runs non-elevated"
		return v
	}

	if run, errRun := elevatedInvocation(req.Command, gitRoot); errRun == nil && req.Authenticated && !isCompositeCommand(req.Command) {
		if chain, errChain := callerChainFn(req.RemoteAddr, daemonPort); errChain == nil {
			names, _, mayUse := agentRights(chain, pol.Agents)
			if !mayUse {
				return refuse("agent " + strings.Join(names, ", ") + " is not activated to use permissions")
			}
			if admin, errAdmin := userIsAdmin(); errAdmin == nil && admin && granted(run, gitRoot, pol) {
				v.Chain = describeChain(chain)
				v.Elevate, v.Reason = true, "permission kept by the operator for this file version"
				return v
			}
		}
	}

	switch {
	case len(atoms) == 0 && req.AskedElevated:
		return refuse("-elevated requested for a command that names no elevated atom")
	case len(atoms) == 0:
		return refuse("not an elevated atom")
	case isCompositeCommand(req.Command):
		return refuse("composite command: an elevated atom runs elevated only as a single invocation (no ;, |, &&, redirection, newline, $( or backtick)")
	case !req.Authenticated:
		return refuse("elevated atom " + atoms[0] + " requested by an unauthenticated caller")
	case switchMissing:
		return refuse("elevated atom " + strings.Join(atoms, ", ") + " is narrowed by a parameter switch that the command lacks")
	}
	// CRP-511: only the script the command really runs can be elevated
	run, errRun := elevatedInvocation(req.Command, gitRoot)
	if errRun != nil {
		return refuse("not one run of one script (" + errRun.Error() + ")")
	}
	target := normalizeAtomPath(run.Path, gitRoot)
	if !slices.Contains(atoms, target) {
		return refuse("the permitted script is not the script being run")
	}
	atoms = []string{target}
	admin, err := userIsAdmin()
	if err != nil {
		return refuse("user not identified (" + err.Error() + ")")
	}
	if !admin {
		return refuse("the user is not an administrator")
	}
	chain, err := callerChainFn(req.RemoteAddr, daemonPort)
	if err != nil {
		return refuse("caller not identified (" + err.Error() + ")")
	}
	v.Chain = describeChain(chain)
	v.CallerTool, _ = directCallerTool(chain, gitRoot, pol.Tools)
	v.Elevate, v.Reason = elevationDecision(v.CallerTool, pol, atoms)
	return v
}

// elevationDecision grants only when the tool is eligible and lists every requested atom. The tool is the
// catalogued caller; without one each atom must be permitted to itself. Pure, so it is unit-tested.
func elevationDecision(caller string, pol *loadedPolicy, atoms []string) (bool, string) {
	for _, a := range atoms {
		tool := caller
		if tool == "" {
			tool = a
		}
		if pol.Tools[tool] != toolEligible {
			return false, "tool " + tool + " is not eligible for elevation: runs non-elevated"
		}
		if !pol.Allowed[tool][a] {
			return false, "atom " + a + " is not in the list of tool " + tool + ": runs non-elevated"
		}
	}
	return len(atoms) > 0, "elevated atom " + strings.Join(atoms, ", ") + " permitted"
}

// elevationRefusal reports whether a request must be refused (BUG-421): -elevated was asked but the verdict
// is non-elevated. The daemon then runs nothing; running the command non-elevated instead let an admin
// trampoline that re-dispatched itself open new windows in an endless loop. Pure, so it is unit-tested.
func elevationRefusal(askedElevated bool, v elevationVerdict) (string, bool) {
	if !askedElevated || v.Elevate {
		return "", false
	}
	return "[DO] -elevated refused, nothing was run: " + v.Path + " path: " + strings.TrimSuffix(v.Reason, ": runs non-elevated") +
		". Elevation is granted only for an elevated atom in the list of an eligible tool and an admin user (CRP-427), " +
		"for example pwsh.exe -File <tool>.ps1.", true
}

var (
	modadvapi32        = syscall.NewLazyDLL("advapi32.dll")
	procDupTokenEx     = modadvapi32.NewProc("DuplicateTokenEx")
	procCPWithTokenW   = modadvapi32.NewProc("CreateProcessWithTokenW")
	procGetShellWindow = moduser32.NewProc("GetShellWindow")
	procGetWndThrPid   = moduser32.NewProc("GetWindowThreadProcessId")
	procTerminateProc  = modkernel32.NewProc("TerminateProcess")
)

// explorerPrimaryToken duplicates the primary token of the shell process (explorer.exe).
func explorerPrimaryToken() (syscall.Token, error) {
	hwnd, _, _ := procGetShellWindow.Call()
	if hwnd == 0 {
		return 0, fmt.Errorf("no shell window (explorer.exe not running)")
	}
	var pid uint32
	procGetWndThrPid.Call(hwnd, uintptr(unsafe.Pointer(&pid)))
	h, err := syscall.OpenProcess(0x1000, false, pid) // PROCESS_QUERY_LIMITED_INFORMATION
	if err != nil {
		return 0, fmt.Errorf("open shell process %d: %w", pid, err)
	}
	defer func() { _ = syscall.CloseHandle(h) }()
	var tok syscall.Token
	if err := syscall.OpenProcessToken(h, 0x0001|0x0002|0x0008, &tok); err != nil { // ASSIGN_PRIMARY|DUPLICATE|QUERY
		return 0, fmt.Errorf("open shell token: %w", err)
	}
	defer func() { _ = tok.Close() }()
	var prim syscall.Token
	r, _, e := procDupTokenEx.Call(uintptr(tok), 0x02000000, 0, 2, 1, uintptr(unsafe.Pointer(&prim))) // MAXIMUM_ALLOWED, SecurityImpersonation, TokenPrimary
	if r == 0 {
		return 0, fmt.Errorf("duplicate shell token: %w", e)
	}
	return prim, nil
}

// buildCommandLine quotes a program and its arguments for CreateProcess.
// isCmdShell reports a cmd.exe /c or /k invocation (BUG-409).
func isCmdShell(program string, args []string) bool {
	base := strings.ToLower(filepath.Base(program))
	return (base == "cmd.exe" || base == "cmd") && len(args) >= 2 && (strings.EqualFold(args[0], "/c") || strings.EqualFold(args[0], "/k"))
}

func buildCommandLine(program string, args []string) string {
	// BUG-409: cmd.exe parses the text after /c or /k itself; escaping it as one argument turned its quotes into \"
	if isCmdShell(program, args) {
		return syscall.EscapeArg(program) + " " + args[0] + " " + strings.Join(args[1:], " ")
	}
	parts := make([]string, 0, len(args)+1)
	parts = append(parts, syscall.EscapeArg(program))
	for _, a := range args {
		parts = append(parts, syscall.EscapeArg(a))
	}
	return strings.Join(parts, " ")
}

func inheritableWriteFile(path string) (syscall.Handle, error) {
	p, err := syscall.UTF16PtrFromString(path)
	if err != nil {
		return 0, err
	}
	sa := syscall.SecurityAttributes{Length: uint32(unsafe.Sizeof(syscall.SecurityAttributes{})), InheritHandle: 1}
	return syscall.CreateFile(p, syscall.GENERIC_WRITE, syscall.FILE_SHARE_READ, &sa, syscall.CREATE_ALWAYS, syscall.FILE_ATTRIBUTE_NORMAL, 0)
}

// ownTokenElevated reports whether this process runs with an elevated token. Any doubt counts as elevated, so
// that a child never gets this process's token unless it is certainly not elevated. Replaced by the unit tests.
var ownTokenElevated = func() bool {
	tok, err := syscall.OpenCurrentProcessToken()
	if err != nil {
		return true
	}
	defer func() { _ = tok.Close() }()
	var value, n uint32
	if err := syscall.GetTokenInformation(tok, 20, (*byte)(unsafe.Pointer(&value)), 4, &n); err != nil { // TokenElevation
		return true
	}
	return value != 0
}

// startUnelevated starts program+args non-elevated: with the explorer token when this process is elevated, else
// with its own token (CreateProcessWithTokenW needs a privilege that only an elevated process holds).
// With capture, stdout/stderr go to
// temp files and the call waits up to timeout; otherwise it returns after the start.
func startUnelevated(program string, args []string, dir string, flags uint32, capture bool, timeout time.Duration) (int, string, string, error) {
	return startUnelevatedRun(program, args, dir, flags, capture, timeout, false)
}

// startUnelevatedRun is startUnelevated; with ask the timeout does not end the call: the operator decides and
// a stop ends the process tree (BUG-502). The internal runs of the daemon keep their fixed timeout.
func startUnelevatedRun(program string, args []string, dir string, flags uint32, capture bool, timeout time.Duration, ask bool) (int, string, string, error) {
	direct := !ownTokenElevated()
	var tok syscall.Token
	var err error
	if !direct {
		if tok, err = explorerPrimaryToken(); err != nil {
			return 1, "", "", fmt.Errorf("non-elevated launch impossible: %w", err)
		}
		defer func() { _ = tok.Close() }()
	}

	si := syscall.StartupInfo{Cb: uint32(unsafe.Sizeof(syscall.StartupInfo{}))}
	desk, _ := syscall.UTF16PtrFromString(`winsta0\default`)
	si.Desktop = desk
	var outPath, errPath string
	var hOut, hErr syscall.Handle
	if capture {
		stamp := fmt.Sprintf("%d-%d", os.Getpid(), time.Now().UnixNano())
		outPath = filepath.Join(os.TempDir(), "lcm-do-"+stamp+".out")
		errPath = filepath.Join(os.TempDir(), "lcm-do-"+stamp+".err")
		if hOut, err = inheritableWriteFile(outPath); err != nil {
			return 1, "", "", fmt.Errorf("stdout file: %w", err)
		}
		if hErr, err = inheritableWriteFile(errPath); err != nil {
			_ = syscall.CloseHandle(hOut)
			return 1, "", "", fmt.Errorf("stderr file: %w", err)
		}
		si.Flags = syscall.STARTF_USESTDHANDLES
		si.StdOutput = hOut
		si.StdErr = hErr
	}
	cl, err := syscall.UTF16PtrFromString(buildCommandLine(program, args))
	if err != nil {
		return 1, "", "", fmt.Errorf("command line: %w", err)
	}
	var wd *uint16
	if dir != "" {
		if wd, err = syscall.UTF16PtrFromString(dir); err != nil {
			return 1, "", "", fmt.Errorf("working directory: %w", err)
		}
	}
	var pi syscall.ProcessInformation
	var startErr error
	if direct {
		if e := syscall.CreateProcess(nil, cl, nil, nil, capture, flags, nil, wd, &si, &pi); e != nil {
			startErr = fmt.Errorf("CreateProcess: %w", e)
		}
	} else if r, _, e := procCPWithTokenW.Call(uintptr(tok), 0, 0, uintptr(unsafe.Pointer(cl)), uintptr(flags), 0, uintptr(unsafe.Pointer(wd)), uintptr(unsafe.Pointer(&si)), uintptr(unsafe.Pointer(&pi))); r == 0 {
		startErr = fmt.Errorf("CreateProcessWithTokenW: %w", e)
	}
	if capture {
		_ = syscall.CloseHandle(hOut)
		_ = syscall.CloseHandle(hErr)
	}
	if startErr != nil {
		return 1, "", "", startErr
	}
	defer func() {
		_ = syscall.CloseHandle(pi.Process)
		_ = syscall.CloseHandle(pi.Thread)
	}()
	if !capture {
		foregroundNewConsole(pi.ProcessId, flags) // BUG-421
		return 0, "", "", nil
	}
	unregister := registerRun(int(pi.ProcessId), buildCommandLine(program, args)) // CRP-358: POST /abort
	defer unregister()
	ms := uint32(syscall.INFINITE)
	if timeout > 0 {
		ms = uint32(timeout.Milliseconds())
	}
	timedOut, stopped := false, ""
	if ask {
		tree, errTree := newProcessTree(int(pi.ProcessId))
		defer tree.close()
		done := make(chan struct{})
		go func() {
			_, _ = syscall.WaitForSingleObject(pi.Process, syscall.INFINITE)
			close(done)
		}()
		if stopped = awaitOrStop(done, timeout, int(pi.ProcessId), buildCommandLine(program, args)); stopped != "" {
			if !tree.terminate() {
				procTerminateProc.Call(uintptr(pi.Process), 1)
				if errTree != nil {
					stopped += "; process tree not tracked: " + errTree.Error()
				}
			}
			<-done
		}
	} else {
		ev, _ := syscall.WaitForSingleObject(pi.Process, ms)
		if timedOut = ev == uint32(syscall.WAIT_TIMEOUT); timedOut {
			procTerminateProc.Call(uintptr(pi.Process), 1)
			_, _ = syscall.WaitForSingleObject(pi.Process, 5000)
		}
	}
	var code uint32
	_ = syscall.GetExitCodeProcess(pi.Process, &code)
	stdout, _ := os.ReadFile(outPath)
	stderr, _ := os.ReadFile(errPath)
	_ = os.Remove(outPath)
	_ = os.Remove(errPath)
	errText := string(stderr)
	if timedOut {
		errText += fmt.Sprintf("\n[DO] timed out after %s; process terminated", timeout)
	}
	if stopped != "" {
		errText += fmt.Sprintf("\n[DO] %s; process tree terminated", stopped)
		if code == 0 {
			code = 1
		}
	}
	return int(code), string(stdout), errText, nil
}

// startDetached starts program+args with the daemon's own token, detached, without redirected standard handles
// (BUG-421): os/exec gives a child the null device as stdin, so an interactive console (pwsh -NoExit, cmd /k)
// read end-of-file and closed at once; an elevated console must stay open (RULE-ELEV-005).
func startDetached(program string, args []string, dir string, flags uint32) error {
	cl, err := syscall.UTF16PtrFromString(buildCommandLine(program, args))
	if err != nil {
		return fmt.Errorf("command line: %w", err)
	}
	var wd *uint16
	if dir != "" {
		if wd, err = syscall.UTF16PtrFromString(dir); err != nil {
			return fmt.Errorf("working directory: %w", err)
		}
	}
	si := syscall.StartupInfo{Cb: uint32(unsafe.Sizeof(syscall.StartupInfo{}))}
	var pi syscall.ProcessInformation
	if err := syscall.CreateProcess(nil, cl, nil, nil, false, flags, nil, wd, &si, &pi); err != nil {
		return fmt.Errorf("CreateProcess: %w", err)
	}
	_ = syscall.CloseHandle(pi.Process)
	_ = syscall.CloseHandle(pi.Thread)
	foregroundNewConsole(pi.ProcessId, flags)
	return nil
}

// foregroundNewConsole brings the console window of a just started process to the foreground in the background
// (BUG-421): the daemon is no foreground process, so Windows left the new console behind the launching terminal.
// Windowless starts are skipped; the HTTP answer does not wait for the window.
func foregroundNewConsole(pid uint32, flags uint32) {
	if flags&createNoWindow != 0 || pid == 0 {
		return
	}
	go func() {
		found, active := activateProcessWindow(pid, 5000)
		if !found || !active {
			fmt.Fprintf(os.Stderr, "[DO] console of pid %d not brought to the foreground (found %t, active %t)\n", pid, found, active)
		}
	}()
}

// handleElevationVerify answers GET /api/elevation/verify?command=...[&elevated=true] with the
// verdict the daemon would apply, without executing anything (CRP-343 D4 dry run).
func handleElevationVerify(w http.ResponseWriter, r *http.Request) {
	if r.Method != http.MethodGet {
		writeJSON(w, http.StatusMethodNotAllowed, map[string]string{"error": "Method not allowed"})
		return
	}
	cmd := strings.TrimSpace(r.URL.Query().Get("command"))
	if cmd == "" {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "query parameter 'command' is required"})
		return
	}
	verdict := verifyLegalElevation(elevationRequest{
		Command:       cmd,
		Authenticated: hasValidKey(r),
		AskedElevated: strings.EqualFold(r.URL.Query().Get("elevated"), "true"),
		RemoteAddr:    r.RemoteAddr,
	}, GetGitRoot())
	writeJSON(w, http.StatusOK, verdict)
}

// isCompositeCommand reports whether a command does more than one invocation (CRP-343): control
// operators outside single quotes, redirection, newlines, subexpressions or backticks anywhere, or
// '&' anywhere but as the leading call operator.
func isCompositeCommand(cmd string) bool {
	trimmed := strings.TrimSpace(cmd)
	if strings.Contains(trimmed, "$(") || strings.Contains(trimmed, "`") || strings.ContainsAny(trimmed, "\r\n") {
		return true
	}
	inSingle, inDouble := false, false
	for i := 0; i < len(trimmed); i++ {
		c := trimmed[i]
		switch {
		case c == '\'' && !inDouble:
			inSingle = !inSingle
		case c == '"' && !inSingle:
			inDouble = !inDouble
		case inSingle || inDouble:
			continue
		case c == ';' || c == '|' || c == '>' || c == '<':
			return true
		case c == '&' && i != 0:
			return true
		}
	}
	return false
}
