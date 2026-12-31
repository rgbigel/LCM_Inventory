/*
================================================================================
FILE NAME      : main.go
PACKAGE        : main
DESCRIPTION    : Unified entrypoint routing between LCM DO CLI client and desktop daemon.
AUTHOR         : Rolf
DATE CREATED   : 2026-11-11 00:00:00
LAST MODIFIED  : 2026-12-29 18:45:17
VERSION        : 11.0.0
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
CHANGE LOG:
2026-11-11 - 10.0.0: Initial implementation.
2026-11-19 - 10.2.1: BUG-348 item 7: gofmt (trailing blank line removed).
================================================================================
*/

package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	args := os.Args[1:]

	if len(args) > 0 && strings.ToLower(args[0]) == "daemon" {
		port := GetDaemonPort()
		for i := 1; i < len(args); i++ {
			if (args[i] == "-port" || args[i] == "--port" || args[i] == "-p") && i+1 < len(args) {
				if p, err := strconv.Atoi(args[i+1]); err == nil && p > 0 {
					port = p
					i++
				}
			}
		}

		err := RunDaemon(port)
		if err != nil {
			fmt.Fprintf(os.Stderr, "Daemon encountered fatal error: %v\n", err)
			os.Exit(1)
		}
		os.Exit(0)
	}

	if len(args) > 0 && strings.ToLower(args[0]) == "consent" { // CRP-511: dialog helper, started by the daemon
		os.Exit(RunConsentHelper(args[1:]))
	}

	if len(args) > 0 && args[0] == "utf8" { // CRP-511: UTF-8 output of a captured run
		os.Exit(RunUtf8(args[1:]))
	}

	exitCode, err := RunClient(args)
	if err != nil {
		fmt.Fprintf(os.Stderr, "Error: %v\n", err)
	}
	os.Exit(exitCode)
}
