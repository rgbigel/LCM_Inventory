# Specification: CRP-439

Module: docs/Proposals/439_CRP-Convergence-record-releases-a-governed-repository/Specification CRP-439.md  
Purpose: Convergence record releases a governed repository for PUBLISH  
Path: LCM_Inventory/docs/Proposals/439_CRP-Convergence-record-releases-a-governed-repository/Specification CRP-439.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-22 16:18:37

```yaml
CRP-ID: CRP-439
Title: Convergence record releases a governed repository for PUBLISH
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 15:43:48
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 7
App-ID: None
```

---

## 1. Executive Summary & Intent
Found with BUG-438 (2026-12-22 00:00:00): a governed repository outside the LCM core is held from push "until a convergence record releases it" (operator 2026-11-20 00:00:00, BUG-389), but no release record exists yet (LCM_PushEligibility.psm1: "the release record arrives with the first convergence CRP"), so SystemConfiguration, BackgroundModifier, AuthorizeMasterUser, BGMSAMVInv, BootEntryManager, Rename_ByContent, VolumeInventory stay local for good (SystemConfiguration: no remote, 11 local commits incl. CRP-434). Target: a convergence record (where, who sets it, what it certifies) that releases a repository; a released repository gets its private remote first and is pushed (operator rule).
- Review: this Specification only (Plan and Walkthrough not written yet).

Retargeted (operator 2026-12-22 00:00:00, approved plan): "there is no such thing as a held repository"; the convergence record
of the original title is not built. The hold came from BUG-389 (operator option A, 2026-11-20 00:00:00).

## 2. Gate 0 Contract

### Target State

- PUBLISH pushes every governed repository with commits not on its remote when it passes `Test-GeneralReadiness.ps1`;
  no repository is held.
- A failing gate 1 (rules link) or gate 2 (UTF-8 BOM) of a governed repository without other pending changes is
  repaired, re-checked and committed as a checkpoint, then pushed; other failures skip the repository with the
  proposed step.
- A repository that is not governed is not pushed; PUBLISH lists it with its onboarding steps.

### Invariants and Exit Criteria

- No rule names a held repository (checked); code and documentation change only.
- The repair commit holds the repair only (checkpoint, RULE-REV-001 item 7; no lifecycle or version change).
- BUG-437 (missing remote created first) and BUG-438 (item stays completed while commits are on no remote) stay.
- Pester `LCM_PushEligibility.Tests.ps1` green; BOM option sandbox-tested; dry run lists the expected repositories.

### Explicit Non-Goals

- No automatic repair for gates 3-6 (syntax, .gitignore / secrets, elevation governance, inventory exclusivity).
- No onboarding of the not-governed repositories in this CRP (listed with their steps; each is its own decision).
