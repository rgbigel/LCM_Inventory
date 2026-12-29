/*
================================================================================
FILE NAME      : sandbox_test.go
PACKAGE        : main
DESCRIPTION    : Port, key file and root follow the tree of the binary (CRP-477).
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
	"testing"
)

func TestTreeDecidesPortKeyAndRoot(t *testing.T) {
	root := t.TempDir()
	saved := ownRoot
	ownRoot = func() string { return root }
	defer func() { ownRoot = saved }()
	t.Setenv("LCM_DAEMON_PORT", "")
	t.Setenv("LCM_DATA_SERVICE_PORT", "")
	if GetDaemonPort() != 9876 || dataServicePort() != 9877 || filepath.Base(keyFilePath()) != "do.key" {
		t.Fatalf("live: port %d, data %d, key %s", GetDaemonPort(), dataServicePort(), keyFilePath())
	}
	if err := os.WriteFile(filepath.Join(root, sandboxStateFile), []byte("{}"), 0o600); err != nil {
		t.Fatal(err)
	}
	if GetDaemonPort() != 8876 || dataServicePort() != 8877 || filepath.Base(keyFilePath()) != "do-sandbox.key" {
		t.Fatalf("sandbox: port %d, data %d, key %s", GetDaemonPort(), dataServicePort(), keyFilePath())
	}
	if GetGitRoot() != root {
		t.Fatalf("sandbox root %s, want %s", GetGitRoot(), root)
	}
}
