/*
================================================================================
FILE NAME      : sandbox.go
PACKAGE        : main
DESCRIPTION    : One binary for live and sandbox (CRP-477): the tree the binary lies in decides port, key file
                 and root. Never rewritten by the sandbox tool, which would change both ports at once.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-29 00:00:00
LAST MODIFIED  : 2026-12-29 00:00:00
VERSION        : 10.2.14
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-29 - 10.2.14: CRP-477 initial.
================================================================================
*/

package main

import (
	"os"
	"path/filepath"
)

const (
	liveDaemonPort    = 9876
	sandboxDaemonPort = 8876
	// sandboxStateFile marks a tree as sandbox (tools/lcm_sandbox.py).
	sandboxStateFile = "sandbox-state.json"
)

// ownRoot is the tree of this binary: <root>/LCM_Inventory/DoT/do.exe; empty when it cannot be told.
var ownRoot = func() string {
	exe, err := os.Executable()
	if err != nil {
		return ""
	}
	return filepath.Dir(filepath.Dir(filepath.Dir(exe)))
}

// inSandbox reports whether this binary lies in a sandbox tree.
func inSandbox() bool {
	root := ownRoot()
	if root == "" {
		return false
	}
	_, err := os.Stat(filepath.Join(root, sandboxStateFile))
	return err == nil
}
