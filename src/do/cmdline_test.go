/*
================================================================================
FILE NAME      : cmdline_test.go
PACKAGE        : main
DESCRIPTION    : BUG-409 command line of cmd.exe /c|/k dispatch stays raw; other programs keep escaping.
AUTHOR         : Rolf, Claude
DATE CREATED   : 2026-12-14 00:00:00
LAST MODIFIED  : 2026-12-14 00:00:00
VERSION        : 10.2.12
GO VERSION     : 1.22+
ENCODING       : ASCII (No BOM)
================================================================================
*/

package main

import "testing"

func TestBuildCommandLineCmdShellRaw(t *testing.T) {
	got := buildCommandLine(`C:\Windows\System32\cmd.exe`, []string{"/c", `notepad++ "D:\R\LCM_AI\.agents\rules\CMDRules.md"`})
	want := `C:\Windows\System32\cmd.exe /c notepad++ "D:\R\LCM_AI\.agents\rules\CMDRules.md"`
	if got != want {
		t.Fatalf("cmd /c command line\n got: %s\nwant: %s", got, want)
	}
}

func TestBuildCommandLineEscapesOtherPrograms(t *testing.T) {
	got := buildCommandLine(`D:\Tools\notepad++.exe`, []string{`D:\R\a b.md`})
	want := `D:\Tools\notepad++.exe "D:\R\a b.md"`
	if got != want {
		t.Fatalf("escaped command line\n got: %s\nwant: %s", got, want)
	}
}

func TestIsCmdShell(t *testing.T) {
	cases := []struct {
		program string
		args    []string
		want    bool
	}{
		{`cmd.exe`, []string{"/c", "dir"}, true},
		{`C:\Windows\System32\CMD.EXE`, []string{"/K", "echo x"}, true},
		{`cmd.exe`, []string{"/c"}, false},
		{`pwsh.exe`, []string{"-Command", "x"}, false},
	}
	for _, c := range cases {
		if got := isCmdShell(c.program, c.args); got != c.want {
			t.Errorf("isCmdShell(%q, %q) = %v, want %v", c.program, c.args, got, c.want)
		}
	}
}
