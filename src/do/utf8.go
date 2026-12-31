/*
================================================================================
FILE NAME      : utf8.go
PACKAGE        : main
DESCRIPTION    : Captured PowerShell runs write UTF-8, so symbols such as status marks arrive as written.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-31 21:20:00
LAST MODIFIED  : 2026-12-31 21:20:00
VERSION        : 11.1.2
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-31 21:20:00 - 11.1.2: CRP-511, "??" in captured output (operator 2026-12-31). A hidden console starts with the
                      old Windows code page; "do utf8 <program> <args>" sets UTF-8 on it and then starts the program
                      with exactly these arguments (no shell reads them).
================================================================================
*/

package main

import (
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

// utf8Wrap puts the UTF-8 starter in front of a PowerShell run; other programs are unchanged.
func utf8Wrap(program string, args []string) (string, []string) {
	name := strings.TrimSuffix(strings.ToLower(filepath.Base(program)), ".exe")
	if name != "pwsh" {
		return program, args
	}
	self, err := os.Executable()
	if err != nil || !strings.EqualFold(filepath.Base(self), "do.exe") {
		return program, args
	}
	return self, append([]string{"utf8", program}, args...)
}

// RunUtf8 is "do utf8 <program> <args>", started by do itself with a hidden console of its own.
func RunUtf8(args []string) int {
	if len(args) == 0 {
		return 1
	}
	const codePageUtf8 = 65001
	setOutput := modkernel32.NewProc("SetConsoleOutputCP")
	if result, _, err := setOutput.Call(codePageUtf8); result == 0 {
		fmt.Fprintf(os.Stderr, "[DO] UTF-8 output not set: %v\n", err)
	}
	command := exec.Command(args[0], args[1:]...)
	command.Stdin, command.Stdout, command.Stderr = os.Stdin, os.Stdout, os.Stderr
	if err := command.Run(); err != nil {
		var exit *exec.ExitError
		if errors.As(err, &exit) {
			return exit.ExitCode()
		}
		fmt.Fprintf(os.Stderr, "[DO] %v\n", err)
		return 1
	}
	return 0
}
