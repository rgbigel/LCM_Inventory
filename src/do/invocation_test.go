package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
)

func TestOnlyTheRunScriptCounts(t *testing.T) {
	root := t.TempDir()
	good := []string{`pwsh -File t\a.ps1 -x`, `pwsh.exe -NoProfile -ExecutionPolicy Bypass -File "t\a.ps1"`,
		`& pwsh t\a.ps1`, `t\a.ps1 -x`, `"t\b c.cmd"`, `cmd.exe /c t\a.cmd`}
	for _, c := range good {
		if _, err := elevatedInvocation(c, root); err != nil {
			t.Errorf("%s: %v", c, err)
		}
	}
	bad := []string{`pwsh -Command t\a.ps1`, `pwsh -EncodedCommand x t\a.ps1`, `pwsh -wd C:\x -File t\a.ps1`,
		`C:\Temp\pwsh.exe -File t\a.ps1`, `whoami t\a.ps1`, `cmd /c whoami t\a.cmd`, `t\a.cmd %PATH%`, `python t\a.py`}
	for _, c := range bad {
		if inv, err := elevatedInvocation(c, root); err == nil {
			t.Errorf("%s: accepted %+v", c, inv)
		}
	}
	inv, err := elevatedInvocation(`pwsh -File C:\x\other.ps1 t\a.ps1`, root)
	if err != nil || !strings.HasSuffix(inv.Path, "other.ps1") {
		t.Fatalf("the script behind -File is the run one: %+v %v", inv, err)
	}
}

// Every admin launcher of DoT and every permitted atom of the live policy still runs exactly its script.
func TestLiveLaunchersAndAtoms(t *testing.T) {
	root, err := filepath.Abs(filepath.Join("..", "..", ".."))
	if err != nil {
		t.Fatal(err)
	}
	dot := filepath.Join(root, "LCM_Inventory", "DoT")
	files, err := filepath.Glob(filepath.Join(dot, "*.cmd"))
	if err != nil || len(files) == 0 {
		t.Skip("no DoT folder")
	}
	line := regexp.MustCompile(`(?m)-elevated -noexit -command "(.*)"\s*$`)
	count := 0
	for _, f := range files {
		data, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		m := line.FindStringSubmatch(string(data))
		if m == nil {
			continue
		}
		command := strings.NewReplacer(`%~dp0`, dot+`\`, `\"`, `"`, `%*`, "").Replace(m[1])
		if _, err := elevatedInvocation(command, root); err != nil {
			t.Errorf("%s: %v (%s)", filepath.Base(f), err, command)
		}
		count++
	}
	data, err := os.ReadFile(filepath.Join(root, "LCM_Inventory", "data", "tools", "elevation_policy.json"))
	if err != nil {
		t.Skip("no policy")
	}
	var policy elevationPolicy
	if err := json.Unmarshal(data, &policy); err != nil {
		t.Fatal(err)
	}
	for _, a := range policy.ElevatedAtoms {
		if strings.EqualFold(filepath.Ext(a.Script), ".ahk") {
			continue
		}
		command := `"` + a.Script + `"`
		if _, err := elevatedInvocation(command, root); err != nil {
			t.Errorf("atom %s: %v", a.Script, err)
		}
	}
	t.Logf("%d launchers, %d atoms", count, len(policy.ElevatedAtoms))
}
