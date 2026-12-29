# Specification: CRP-479

Module: docs/Proposals/479_CRP-Sandbox-open-items-carried-from-CRP-477/Specification CRP-479.md  
Purpose: Sandbox open items carried from CRP-477  
Path: LCM_Inventory/docs/Proposals/479_CRP-Sandbox-open-items-carried-from-CRP-477/Specification CRP-479.md  
Authors: rgbig, Claude  
Version: 10.8  
Status: Withdrawn  
Date: 2026-12-29 16:46:19

```yaml
CRP-ID: CRP-479
Title: Sandbox open items carried from CRP-477
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: rgbig, Claude
Date: 2026-12-29 16:46:19
Status: Withdrawn
Plan-State: withdrawn
Progress-State: deferred
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Open items of CRP-477, carried at its acceptance so nothing stays only in its bundle.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.

## Open items carried from CRP-477

- Live trials: relative links and git commit inside an image; image hooks starting live D: tools; new, relocate, transfer, real pull (CRP-473 dry run only, ledger still suggested); pull does not bring the ledger back; exit criteria 1 and 2 of CRP-253.
- Not built: absolute links of older images; other live tools refusing a copied sandbox tree; later sandbox GoodMorning reporting image date and memory; trampolines, tool catalog, macro-definitions, Requirements; CRP registration at pull; live-side enforcement that Sandbox_Root is not written.
- Open points: Copilot (guard untested) and Antigravity memory; PATH and user Git settings pointing into D:; whether a dismounted image loses changes; ledger title of CRP-253; junction guard gap on whole-tree restore and onboarding of lcm_junction_guard.py (BUG-395); root authority for launchers (D-45).
- bcr does not work inside a sandbox (review runs from live: lcm_sandbox.py review).
- new honours the BCR pin and would mount an older image; mount-record and registry fixes untested.
- Sandbox do client withholds the daemon key on a mounted drive (listener path \Device\MimVolume), so its requests are unauthenticated.
- IsProcessElevated (src/do/winutil.go) passes a process id where a handle is needed.
- init still builds do.exe; remove that step now that the live do.exe holds the sandbox logic. Ports chosen at run time instead of rewritten.
- Completion can re-add a removed submodule reference in the root repository (seen with BUG-478).
- Unit test test_lcm_atoms.test_scan_records_real_calls_only: one unexplained error in a combined run.
- Found in code reading 2026-12-29 00:00:00 (not tried; predates CRP-477): a single command that only names a listed atom as an argument is judged like a call of it, so another program could be run elevated (src/do/elevation.go namedAtoms / verifyLegalElevation). Needs an operator decision (BUG).
- Many lcm_data_service.py processes serve port 9877 at once (nine seen 2026-12-29 00:00:00).

- Recheck the d:\Tools to sandbox drive rewrite (files, tools.db, PATH) for non-portable tools; live-check the Copilot D: guard and the Python extension message.
- Cause of the re-added reference: tools/Submit-ReviewResult.ps1 'git reset -q' undoes a staged 'git rm --cached'; a removal-only change then has nothing to commit and stops the completion (seen 2026-12-29 00:00:00 at CRP-477).
