/*
================================================================================
FILE NAME      : invocation.go
PACKAGE        : main
DESCRIPTION    : The script an elevated command really runs, and the program and arguments that run exactly it.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-31 20:30:00
LAST MODIFIED  : 2026-12-31 20:30:00
VERSION        : 11.0.4
GO VERSION     : 1.22+
ENCODING       : UTF-8 (No BOM)
================================================================================
CHANGE LOG:
2026-12-31 20:30:00 - 11.0.4: CRP-511, only the script being run is elevated (operator 2026-12-31). Before, a
                      permitted script named anywhere in a command elevated the whole command.
================================================================================
*/

package main

import (
	"fmt"
	"os/exec"
	"path/filepath"
	"strings"
)

// invocation is what an elevated command runs: the script and the direct start of it, with no shell re-reading
// the command text.
type invocation struct {
	Script  string // as named in the command
	Path    string // absolute path of the script
	Program string
	Args    []string
}

var (
	psSwitches = map[string]bool{"-noprofile": true, "-nop": true, "-noexit": true, "-noe": true, "-nologo": true,
		"-nol": true, "-noninteractive": true, "-noni": true, "-sta": true, "-mta": true}
	// -WorkingDirectory is deliberately absent: it would move a relative script path to another file.
	psValues = map[string]bool{"-executionpolicy": true, "-ex": true, "-ep": true, "-windowstyle": true, "-w": true}
)

// trustedProgram accepts a program named bare or by the path the daemon itself would resolve.
func trustedProgram(token, name string) (string, error) {
	found, err := exec.LookPath(name)
	if err != nil {
		return "", fmt.Errorf("%s not found: %w", name, err)
	}
	if strings.ContainsAny(token, `\/`) && !strings.EqualFold(filepath.Clean(token), filepath.Clean(found)) {
		return "", fmt.Errorf("%s is not the program the daemon uses", token)
	}
	return found, nil
}

// elevatedInvocation reads the command as one run of one script; every other form is refused.
func elevatedInvocation(cmdStr, gitRoot string) (invocation, error) {
	var none invocation
	tokens := splitCommandLine(strings.TrimSpace(strings.TrimPrefix(strings.TrimSpace(cmdStr), "&")))
	if len(tokens) == 0 {
		return none, fmt.Errorf("empty command")
	}
	full := func(script string) string {
		if filepath.IsAbs(script) {
			return filepath.Clean(script)
		}
		return filepath.Join(gitRoot, script)
	}
	first := tokens[0]
	switch strings.ToLower(filepath.Ext(first)) {
	case ".ps1":
		program, err := trustedProgram("pwsh.exe", "pwsh.exe")
		if err != nil {
			return none, err
		}
		args := append([]string{"-NoProfile", "-ExecutionPolicy", "Bypass", "-File", full(first)}, tokens[1:]...)
		return invocation{Script: first, Path: full(first), Program: program, Args: args}, nil
	case ".cmd", ".bat", ".reg":
		return cmdInvocation(first, full(first), tokens[1:])
	}
	switch name := strings.TrimSuffix(strings.ToLower(filepath.Base(first)), ".exe"); name {
	case "pwsh", "powershell":
		program, err := trustedProgram(first, name+".exe")
		if err != nil {
			return none, err
		}
		for i := 1; i < len(tokens); i++ {
			flag := strings.ToLower(tokens[i])
			switch {
			case psSwitches[flag]:
			case psValues[flag]:
				i++
			case (flag == "-file" || flag == "-f") && i+1 < len(tokens), !strings.HasPrefix(flag, "-"):
				if strings.HasPrefix(flag, "-") {
					i++
				}
				if !strings.EqualFold(filepath.Ext(tokens[i]), ".ps1") {
					return none, fmt.Errorf("%s is not a script", tokens[i])
				}
				args := append([]string{}, tokens[1:]...)
				args[i-1] = full(tokens[i])
				return invocation{Script: tokens[i], Path: full(tokens[i]), Program: program, Args: args}, nil
			default:
				return none, fmt.Errorf("switch %s does not run a named script", tokens[i])
			}
		}
	case "cmd":
		if _, err := trustedProgram(first, "cmd.exe"); err != nil {
			return none, err
		}
		if len(tokens) > 2 && (strings.EqualFold(tokens[1], "/c") || strings.EqualFold(tokens[1], "/k")) {
			return cmdInvocation(tokens[2], full(tokens[2]), tokens[3:])
		}
	}
	return none, fmt.Errorf("the command does not run a script directly")
}

// cmdInvocation starts a batch or registry file through cmd.exe; characters cmd would expand are refused.
func cmdInvocation(script, path string, rest []string) (invocation, error) {
	var none invocation
	switch strings.ToLower(filepath.Ext(script)) {
	case ".cmd", ".bat", ".reg":
	default:
		return none, fmt.Errorf("%s is not a batch file", script)
	}
	program, err := trustedProgram("cmd.exe", "cmd.exe")
	if err != nil {
		return none, err
	}
	line := `call "` + path + `"`
	for _, a := range append([]string{path}, rest...) {
		if strings.ContainsAny(a, "%^!&|<>\"") {
			return none, fmt.Errorf("characters cmd.exe would expand in %q", a)
		}
	}
	for _, a := range rest {
		line += ` "` + a + `"`
	}
	return invocation{Script: script, Path: path, Program: program, Args: []string{"/c", line}}, nil
}
