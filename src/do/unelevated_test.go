/*
================================================================================
FILE NAME      : unelevated_test.go
PACKAGE        : main
DESCRIPTION    : Launch path of non-elevated children (CRP-477).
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
	"strings"
	"testing"
	"time"
)

func TestUnelevatedProcessStartsDirectly(t *testing.T) {
	if ownTokenElevated() {
		t.Skip("needs a test run that is not elevated")
	}
	code, out, _, err := startUnelevated(`C:\Windows\System32\cmd.exe`, []string{"/c", "echo direct& exit 3"}, "", createNoWindow, true, 30*time.Second)
	if err != nil || code != 3 || !strings.Contains(out, "direct") {
		t.Fatalf("code=%d out=%q err=%v", code, out, err)
	}
}

// A process that counts as elevated never hands its own token to a child.
func TestElevatedProcessKeepsTheExplorerTokenPath(t *testing.T) {
	if ownTokenElevated() {
		t.Skip("needs a test run that is not elevated")
	}
	saved := ownTokenElevated
	ownTokenElevated = func() bool { return true }
	defer func() { ownTokenElevated = saved }()
	_, _, _, err := startUnelevated(`C:\Windows\System32\cmd.exe`, []string{"/c", "exit 0"}, "", createNoWindow, true, 30*time.Second)
	if err == nil || !strings.Contains(err.Error(), "CreateProcessWithTokenW") {
		t.Fatalf("expected the explorer token path, got %v", err)
	}
}
