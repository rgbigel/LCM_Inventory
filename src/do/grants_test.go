package main

import (
	"os"
	"path/filepath"
	"testing"
)

func TestAgentRights(t *testing.T) {
	agents := []policyAgent{{Name: "A", Program: "claude.exe", Dialog: true, Use: false}, {Name: "B", Program: "other.exe", Dialog: false, Use: true}}
	chain := []callerProcess{{Image: `C:\x\pwsh.exe`}, {Image: `C:\x\Claude.exe`}}
	names, dialog, use := agentRights(chain, agents)
	if len(names) != 1 || !dialog || use {
		t.Fatal(names, dialog, use)
	}
	if _, dialog, use := agentRights(append(chain, callerProcess{Image: `C:\x\other.exe`}), agents); dialog || use {
		t.Fatal("two agents: the rights of both must allow")
	}
	if names, dialog, use := agentRights(chain[:1], agents); len(names) != 0 || !dialog || !use {
		t.Fatal("no agent, no restriction")
	}
}

func TestAgentWithSeveralPrograms(t *testing.T) {
	agents := []policyAgent{{Name: "G", Program: "agy.exe;antigravity ide.exe"}}
	for _, image := range []string{`C:\x\agy.exe`, `C:\x\Antigravity IDE.exe`} {
		if names, dialog, use := agentRights([]callerProcess{{Image: image}}, agents); len(names) != 1 || dialog || use {
			t.Fatal(image, names, dialog, use)
		}
	}
}

func TestGrantFollowsFileContent(t *testing.T) {
	root := t.TempDir()
	path := filepath.Join(root, "a.ps1")
	if err := os.WriteFile(path, []byte("one"), 0o600); err != nil {
		t.Fatal(err)
	}
	pol := newLoadedPolicy()
	pol.Grants["a.ps1"] = fileHash(path)
	run := invocation{Path: path}
	if !granted(run, root, pol) {
		t.Fatal("kept permission not found")
	}
	if err := os.WriteFile(path, []byte("two"), 0o600); err != nil {
		t.Fatal(err)
	}
	if granted(run, root, pol) {
		t.Fatal("changed script still permitted")
	}
}
