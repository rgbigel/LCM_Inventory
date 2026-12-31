/*
================================================================================
FILE NAME      : timeout.go
PACKAGE        : main
DESCRIPTION    : A synchronous call that passes its timeout is not stopped: the operator is asked on the
                 desktop and it keeps running until he or she says stop. Stopping ends the whole process tree.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-30 19:00:00
LAST MODIFIED  : 2026-12-30 19:00:00
VERSION        : 11.0.2
GO VERSION     : 1.22+
ENCODING       : UTF-8 (no BOM)
================================================================================
CHANGE LOG:
2026-12-30 19:00:00 - 11.0.2: BUG-502 initial implementation.
================================================================================
*/

package main

import (
	"fmt"
	"os"
	"syscall"
	"time"
	"unsafe"
)

var (
	procCreateJobObjectW   = modkernel32.NewProc("CreateJobObjectW")
	procAssignProcessToJob = modkernel32.NewProc("AssignProcessToJobObject")
	procTerminateJobObject = modkernel32.NewProc("TerminateJobObject")
	procMessageBoxW        = moduser32.NewProc("MessageBoxW")
	procFindWindowW        = moduser32.NewProc("FindWindowW")
	procPostMessageW       = moduser32.NewProc("PostMessageW")
)

// processTree is a job object holding a started process and everything it starts.
type processTree struct{ job syscall.Handle }

// newProcessTree puts the running process pid into a job of its own.
func newProcessTree(pid int) (*processTree, error) {
	job, _, err := procCreateJobObjectW.Call(0, 0)
	if job == 0 {
		return nil, fmt.Errorf("create job object: %w", err)
	}
	tree := &processTree{job: syscall.Handle(job)}
	const terminateAndSetQuota = 0x0001 | 0x0100
	process, errOpen := syscall.OpenProcess(terminateAndSetQuota, false, uint32(pid))
	if errOpen != nil {
		tree.close()
		return nil, fmt.Errorf("open process %d: %w", pid, errOpen)
	}
	defer func() { _ = syscall.CloseHandle(process) }()
	if r, _, errAssign := procAssignProcessToJob.Call(job, uintptr(process)); r == 0 {
		tree.close()
		return nil, fmt.Errorf("assign process %d to its job: %w", pid, errAssign)
	}
	return tree, nil
}

// terminate ends every process of the tree; it is safe on a nil tree.
func (t *processTree) terminate() bool {
	if t == nil {
		return false
	}
	r, _, _ := procTerminateJobObject.Call(uintptr(t.job), 1)
	return r != 0
}

// close releases the job handle without ending any process.
func (t *processTree) close() {
	if t != nil {
		_ = syscall.CloseHandle(t.job)
	}
}

// desktopPresent reports whether somebody can see a dialog of this process. Replaced by the unit tests.
var desktopPresent = func() bool { return GetCurrentSessionID() != 0 }

// askStop shows the dialog and returns true only for an explicit Yes. Replaced by the unit tests.
var askStop = func(title, text string) bool {
	const yesNoCancel, question, secondDefault, foreground, topmost = 0x3, 0x20, 0x100, 0x10000, 0x40000
	const answerYes = 6
	t, errTitle := syscall.UTF16PtrFromString(title)
	m, errText := syscall.UTF16PtrFromString(text)
	if errTitle != nil || errText != nil {
		return false
	}
	go WaitForWindowForeground(title, 5000) // CRP-511: started by the daemon, the dialog would stay in the taskbar
	r, _, _ := procMessageBoxW.Call(0, uintptr(unsafe.Pointer(m)), uintptr(unsafe.Pointer(t)),
		yesNoCancel|question|secondDefault|foreground|topmost)
	return r == answerYes
}

// dismissAsk closes the dialog of a call that has ended meanwhile (answered as Cancel: keep).
func dismissAsk(title string, answered <-chan bool) {
	t, err := syscall.UTF16PtrFromString(title)
	if err != nil {
		return
	}
	class, err := syscall.UTF16PtrFromString("#32770")
	if err != nil {
		return
	}
	const closeMessage = 0x0010
	for range 40 {
		if hwnd, _, _ := procFindWindowW.Call(uintptr(unsafe.Pointer(class)), uintptr(unsafe.Pointer(t))); hwnd != 0 {
			_, _, _ = procPostMessageW.Call(hwnd, closeMessage, 0, 0)
		}
		select {
		case <-answered:
			return
		case <-time.After(50 * time.Millisecond):
		}
	}
}

// awaitOrStop waits for done. Each time timeout passes, the operator decides: keep waiting (also while the
// dialog is unanswered) or stop. It returns the reason when the caller has to end the process tree, else "".
func awaitOrStop(done <-chan struct{}, timeout time.Duration, pid int, command string) string {
	if timeout <= 0 {
		<-done
		return ""
	}
	start := time.Now()
	for {
		select {
		case <-done:
			return ""
		case <-time.After(timeout):
		}
		if !desktopPresent() {
			return fmt.Sprintf("timed out after %s, no desktop to ask", timeout)
		}
		title := fmt.Sprintf("LCM DO: still running (process %d.%d)", os.Getpid(), pid)
		shown := []rune(command)
		if len(shown) > 300 {
			shown = append(shown[:300], []rune("...")...)
		}
		text := fmt.Sprintf("This command is still running after %d s:\n\n%s\n\nStop it, with all processes it started?\n\nNo or Cancel: keep waiting.",
			int(time.Since(start).Seconds()), string(shown))
		answered := make(chan bool, 1)
		go func() { answered <- askStop(title, text) }()
		select {
		case <-done:
			dismissAsk(title, answered)
			return ""
		case stop := <-answered:
			if stop {
				return fmt.Sprintf("stopped by the operator after %d s", int(time.Since(start).Seconds()))
			}
		}
	}
}
