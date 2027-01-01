/*
================================================================================
FILE NAME      : session_lock.go
PACKAGE        : main
DESCRIPTION    : Whether the daemon's Windows session is locked; a lock ends the session ticket, so that the next
                 sign-in starts without one (CRP-540).
AUTHOR         : Rolf, Claude
DATE CREATED   : 2027-01-01 17:30:00
LAST MODIFIED  : 2027-01-01 17:30:00
VERSION        : 11.0.0
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2027-01-01 17:30:00 - 11.0.0: CRP-540 WTSSessionInfoEx; the secure desktop of an elevation prompt is no lock.
================================================================================
*/

package main

import (
	"fmt"
	"syscall"
	"unsafe"
)

// sessionFlags reads WTSINFOEXW.SessionFlags of the current session: 0 locked, 1 unlocked.
func sessionFlags() (int32, error) {
	dll := syscall.NewLazyDLL("wtsapi32.dll")
	query, free := dll.NewProc("WTSQuerySessionInformationW"), dll.NewProc("WTSFreeMemory")
	var buffer unsafe.Pointer
	var length uint32
	const currentSession, wtsSessionInfoEx = ^uintptr(0) & 0xFFFFFFFF, 25
	ok, _, err := query.Call(0, currentSession, wtsSessionInfoEx,
		uintptr(unsafe.Pointer(&buffer)), uintptr(unsafe.Pointer(&length)))
	if ok == 0 {
		return -1, fmt.Errorf("session information: %w", err)
	}
	defer func() { _, _, _ = free.Call(uintptr(buffer)) }()
	// Level (4 bytes, padded to 8), then SessionId, SessionState, SessionFlags
	if length < 20 {
		return -1, fmt.Errorf("session information: %d bytes", length)
	}
	return *(*int32)(unsafe.Add(buffer, 16)), nil
}

// sessionLocked is true only for a session known to be locked; replaced in tests.
var sessionLocked = func() bool {
	flags, err := sessionFlags()
	return err == nil && flags == 0
}
