# Specification: CRP-430

Module: docs/Proposals/430_CRP-DO-binary-carries-its-source-version-in-the-PE-ver/Specification CRP-430.md  
Purpose: DO binary carries its source version in the PE version resource  
Path: LCM_Inventory/docs/Proposals/430_CRP-DO-binary-carries-its-source-version-in-the-PE-ver/Specification CRP-430.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-22 13:44:21

```yaml
CRP-ID: CRP-430
Title: DO binary carries its source version in the PE version resource
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 13:44:21
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22 (BUG-429 review): the DO display shows the PE header of DoT/do.exe, but the binary has no version resource (FileVersion / ProductVersion empty), so the display cannot show the source version (now 10.2.20, the Version reported by /status from daemon.go). Target: every build of src/do embeds the source version (and product name) in the PE version resource, from the one version constant of the source, and the DO display shows it.
- Review: the code (src/do version constant, tools/build_do.py, Show-LcmDaemon.ps1) and this Specification; evidence in the Walkthrough.

## 2. Gate 0 Contract
### Target State
- `src/do/version.go` holds the one version constant; GET `/status`, `do -v` and the PE version resource of `DoT/do.exe` (FileVersion, ProductVersion) report it.
- `tools/build_do.py` builds the binary with go-winres (operator 2026-12-24 00:00:00) and deploys it; `go` and `go-winres` are requisite entries of the tools.db table `runtimes` (operator 2026-12-24 00:00:00) and of Requirements section 1.
- The DO display (ShowDaemon) shows the binary's version next to the `/status` version.

### Invariants and Exit Criteria
- go vet, go test, build check of the resource, deployed daemon reports the same version; the binary keeps its execution behaviour (no manifest added).

### Explicit Non-Goals
- No icon, no manifest, no other change of the daemon.
