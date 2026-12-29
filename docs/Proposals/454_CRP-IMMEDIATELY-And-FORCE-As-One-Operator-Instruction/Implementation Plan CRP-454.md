# Implementation Plan: CRP-454 - IMMEDIATELY And FORCE As One Operator Instruction

Date: 2026-12-26 16:01:11

Changes as carried out (completed 2026-12-26 00:00:00 without review, operator IMMEDIATELY; two later commits under this item).

| Where | Change |
|:---|:---|
| RULE-REV-001 | one definition: `FORCE` and `-Force` are aliases of `IMMEDIATELY` (also the item action Force / Immediately); scope, lifetime, single cohort member |
| RULE-LCM-002, 007, 008, 014, 026; two rationale documents | follow RULE-REV-001 |
| `tools/Invoke-ProposalAction.ps1` | `-Immediately` sets `-Force`; BUG reclassification removed; the cohort completion receives `-Force` |
| `tools/Complete-Review.ps1` | alias `-Immediately`; open-items, documentation and lifecycle checks no longer skippable; `COH-<prime>` completes through the items path and closes the cohort; a single cohort member is only recorded as accepted; placeholder Plan or Walkthrough refused; the instruction is stored (`bcr_bypass_authorized`, user, time, cohort in `bcr_scope`) |
| `modules/ProposalManager.psm1` | `Enable-LcmImmediateBugRecovery` removed; a new cohort carries `closed_at` |
| `assets/CM_CONTROL_HUB.html` | one item action Force / Immediately (runs `complete -Immediately`), "Immediately (quality deferral)" removed; `IMMEDIATELY` badge on item and cohort card |
| `tools/Show-LcmControl.ps1`, `tools/Show-ToolsExplorer.ps1`, `docs/Implementation.md`, emergency flow diagram | help and documentation |
| RULE-DOC-011 | completion refuses placeholder documents |
| `tests/` | recovery tests removed; Control Hub expectation corrected; placeholder refusal tested |
