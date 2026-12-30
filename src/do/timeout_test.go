/*
================================================================================
FILE NAME      : timeout_test.go
PACKAGE        : main
DESCRIPTION    : Tests of the operator decision on a timeout; the dialog is replaced, no window opens.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-30 19:00:00
LAST MODIFIED  : 2026-12-30 19:00:00
VERSION        : 11.0.2
GO VERSION     : 1.22+
ENCODING       : UTF-8 (no BOM)
================================================================================
CHANGE LOG:
2026-12-30 19:00:00 - 11.0.2: BUG-502 initial tests.
================================================================================
*/

package main

import (
	"context"
	"strings"
	"testing"
	"time"
)

func stubAsk(t *testing.T, desktop bool, answer bool) *int {
	t.Helper()
	asked := 0
	oldDesktop, oldAsk := desktopPresent, askStop
	desktopPresent = func() bool { return desktop }
	askStop = func(string, string) bool { asked++; return answer }
	t.Cleanup(func() { desktopPresent, askStop = oldDesktop, oldAsk })
	return &asked
}

// The inner cmd.exe and ping are grandchildren: they hold the output pipes, so only a tree stop returns early.
const slowTree = `cmd.exe /c cmd.exe /c ping -n 20 127.0.0.1`

func TestStopEndsProcessTree(t *testing.T) {
	asked := stubAsk(t, true, true)
	start := time.Now()
	code, _, stderr, _ := executeSynchronous(context.Background(), slowTree, "", true, time.Second)
	if code == 0 || !strings.Contains(stderr, "stopped by the operator") {
		t.Fatalf("code %d, stderr %q", code, stderr)
	}
	if time.Since(start) > 8*time.Second || *asked != 1 {
		t.Fatalf("took %s, asked %d times", time.Since(start), *asked)
	}
}

func TestKeepWaitingLetsTheCommandFinish(t *testing.T) {
	asked := stubAsk(t, true, false)
	code, stdout, stderr, _ := executeSynchronous(context.Background(), `cmd.exe /c ping -n 4 127.0.0.1`, "", true, time.Second)
	if code != 0 || *asked == 0 || !strings.Contains(stdout, "127.0.0.1") {
		t.Fatalf("code %d, asked %d, stderr %q", code, *asked, stderr)
	}
}

func TestWithoutDesktopTheTreeIsEnded(t *testing.T) {
	asked := stubAsk(t, false, false)
	code, _, stderr, _ := executeSynchronous(context.Background(), slowTree, "", true, time.Second)
	if code == 0 || *asked != 0 || !strings.Contains(stderr, "no desktop to ask") {
		t.Fatalf("code %d, asked %d, stderr %q", code, *asked, stderr)
	}
}
