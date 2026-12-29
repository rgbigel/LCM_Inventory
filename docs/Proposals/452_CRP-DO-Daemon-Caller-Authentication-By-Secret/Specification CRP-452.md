# Specification: CRP-452

Module: docs/Proposals/452_CRP-DO-Daemon-Caller-Authentication-By-Secret/Specification CRP-452.md  
Purpose: DO Daemon Caller Authentication By Secret  
Path: LCM_Inventory/docs/Proposals/452_CRP-DO-Daemon-Caller-Authentication-By-Secret/Specification CRP-452.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-26 13:43:49

```yaml
CRP-ID: CRP-452
Title: DO Daemon Caller Authentication By Secret
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-26 13:43:49
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 7
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-26 00:00:00 (former workplan decision D-36): the DO daemon authenticates callers by a secret that a web page cannot obtain, never by a self-declared caller field. The CRP-309 tokens are inadequate; the BUG-347 guard (foreign origin 403, non-JSON 415) is only the first layer. The current daemon code has not been checked against this.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
Narrowed by the operator on 2026-12-29 17:46:50 (choice A). The key itself and the refusal of browser requests exist (CRP-343,
src/do/auth.go). What remains: a local program without the key is still accepted on state-changing routes (never elevated).

### Target State
Every LCM caller of a state-changing daemon route sends the per-boot key, and the daemon refuses a request without it
(the transition of CRP-343 ends; no environment setting is needed to require it).

### Callers that send no key today (read in the code on 2026-12-29 17:46:50)
- `tools/Invoke-LcmDo.ps1`, `tools/Invoke-LcmAction.ps1`, `tools/Invoke-MacriumDailyBcrBaseline.ps1` (/execute, /api/action)
- `modules/ProposalManager.psm1` (/hub-refresh), `modules/LcmProgressAtom.psm1` (/progress/update),
  `modules/LcmStandardDisplay.psm1` (/displays, /foreground), `modules/LcmToolCatalog.psm1` (/report_incident)
- /stop: `tools/build_do.py`, `tools/Register-LcmDesktopDaemon.ps1`, `tools/Show-LcmDaemon.ps1`,
  `tools/Invoke-LcmRepositoryNamingMigrationStaged.ps1`
- Already sending it: `modules/LcmDoClient.psm1`, `do.exe` (src/do/client.go), pages served by the daemon.

### Invariants and Exit Criteria
- No web page can obtain the key; a request without it runs nothing and is logged.
- Elevation rules (CRP-427) stay unchanged.
- The daemon log shows no "unauthenticated client" entry from an LCM tool; tests cover the refusal.
- The sandbox `do` client must send its key on a mounted drive too (today it withholds it, the listener path reads
  `\Device\MimVolume...`); without that a sandbox could run nothing.

### Explicit Non-Goals
Protection against other programs of the operator account (they can read the key file, which is intended); a new secret
mechanism.
