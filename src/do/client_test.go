/*
================================================================================
FILE NAME      : client_test.go
PACKAGE        : main
DESCRIPTION    : BUG-496 tests: a missing daemon is started once; a timeout is not called unreachable.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-30 13:33:54
LAST MODIFIED  : 2026-12-30 13:33:54
VERSION        : 11.0.1
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-30 13:33:54 - 11.0.1: BUG-496 initial.
================================================================================
*/

package main

import (
	"context"
	"net"
	"strings"
	"testing"
)

func TestEnsureDaemonStartsOnlyWhenNothingListens(t *testing.T) {
	l, err := net.Listen("tcp", "127.0.0.1:0")
	if err != nil {
		t.Fatal(err)
	}
	port := l.Addr().(*net.TCPAddr).Port
	starts := 0
	if err := ensureDaemon(port, func() error { starts++; return nil }); err != nil || starts != 0 {
		t.Fatalf("listening: err %v, starts %d", err, starts)
	}
	if err := l.Close(); err != nil {
		t.Fatal(err)
	}
	var again net.Listener
	start := func() error {
		starts++
		again, err = net.Listen("tcp", l.Addr().String())
		return err
	}
	if err := ensureDaemon(port, start); err != nil || starts != 1 {
		t.Fatalf("not listening: err %v, starts %d", err, starts)
	}
	_ = again.Close()
}

func TestDaemonStartCommandIsSymmetrical(t *testing.T) {
	live := strings.Join(daemonStartCommand(false, `X:\Tree`, "op"), " ")
	if live != "schtasks.exe /run /tn LCM_DesktopDaemon_op" {
		t.Fatal(live)
	}
	sandbox := strings.Join(daemonStartCommand(true, `X:\Tree`, "op"), " ")
	if sandbox != `cmd.exe /d /c X:\Tree\LCM_Inventory\DoT\lcmsandbox.cmd awake` {
		t.Fatal(sandbox)
	}
}

func TestSendErrorNamesATimeout(t *testing.T) {
	text := sendError("why", 9876, 30, context.DeadlineExceeded).Error()
	if strings.Contains(text, "unreachable") || !strings.Contains(text, "within 40 s") {
		t.Fatal(text)
	}
}
