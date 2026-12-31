/*
================================================================================
FILE NAME      : grants.go
PACKAGE        : main
DESCRIPTION    : Permanent permissions bound to the file hash, and agent activation (CRP-511).
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-31 21:00:00
LAST MODIFIED  : 2026-12-31 21:00:00
VERSION        : 11.1.0
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-31 21:00:00 - 11.1.0: CRP-511 parts 2 and 3.
================================================================================
*/

package main

import (
	"context"
	"fmt"
	"net/http"
	"path/filepath"
	"slices"
	"sort"
	"strings"
	"time"
)

// permissionScript changes permissions and activation; it is never kept, so each change needs the Windows prompt.
const permissionScript = "lcm_inventory/tools/set-lcmelevationgrant.ps1"

type policyGrant struct {
	Script string `json:"script"`
	Sha256 string `json:"sha256"`
}

type policyAgent struct {
	Name    string `json:"name"`
	Program string `json:"program"`
	Dialog  bool   `json:"dialog"`
	Use     bool   `json:"use"`
}

// agentRights returns the agents on the caller chain and what all of them may do. An agent started by an agent is
// on the chain below it, so it never gets more than its starter.
func agentRights(chain []callerProcess, agents []policyAgent) (names []string, mayDialog, mayUse bool) {
	mayDialog, mayUse = true, true
	for _, a := range agents {
		programs := strings.Split(strings.ToLower(a.Program), ";") // an agent may run under several names
		for i := range chain {
			if image := strings.ToLower(filepath.Base(chain[i].Image)); image != "" && slices.Contains(programs, image) {
				names = append(names, a.Name)
				mayDialog, mayUse = mayDialog && a.Dialog, mayUse && a.Use
				break
			}
		}
	}
	return names, mayDialog, mayUse
}

// granted reports whether the operator kept a permission for the script in its present content.
func granted(run invocation, gitRoot string, pol *loadedPolicy) bool {
	hash, ok := pol.Grants[normalizeAtomPath(run.Path, gitRoot)]
	return ok && hash != "" && strings.EqualFold(hash, fileHash(run.Path))
}

// runElevationTool changes permissions with the daemon's own token. Replaced by the unit tests.
var runElevationTool = func(args ...string) error {
	gitRoot := GetGitRoot()
	program, err := trustedProgram("pwsh.exe", "pwsh.exe")
	if err != nil {
		return err
	}
	all := append([]string{"-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
		filepath.Join(gitRoot, "LCM_Inventory", "tools", "Set-LcmElevationGrant.ps1")}, args...)
	code, stdout, stderr, _ := runCaptured(context.Background(), "elevation permission change", program, all, gitRoot, true, time.Minute)
	if code != 0 {
		return fmt.Errorf("exit %d: %s %s", code, strings.TrimSpace(stdout), strings.TrimSpace(stderr))
	}
	return nil
}

// handleElevationGrants lists the permanent permissions (GET) and removes one (POST ?script=).
func handleElevationGrants(w http.ResponseWriter, r *http.Request) {
	gitRoot := GetGitRoot()
	if r.Method == http.MethodPost {
		script := r.URL.Query().Get("script")
		if !hasValidKey(r) || script == "" {
			writeJSON(w, http.StatusBadRequest, map[string]string{"error": "daemon key and script required"})
			return
		}
		if err := runElevationTool("revoke", "--script", script); err != nil {
			writeJSON(w, http.StatusInternalServerError, map[string]string{"error": err.Error()})
			return
		}
	}
	grants := make([]policyGrant, 0)
	for script, hash := range loadPolicy(gitRoot).Grants {
		grants = append(grants, policyGrant{Script: script, Sha256: hash})
	}
	sort.Slice(grants, func(i, j int) bool { return grants[i].Script < grants[j].Script })
	writeJSON(w, http.StatusOK, grants)
}
