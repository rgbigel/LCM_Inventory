# Implementation Plan: CRP-397 - BCR Baseline Drive Allocation And Pinning

Module: docs/Proposals/397_CRP-BCR-Baseline-Drive-Allocation-And-Pinning/Implementation Plan CRP-397.md
Purpose: Concrete changes per file for CRP-397 and their Gate 0 traceability.
Path: LCM_Inventory/docs/Proposals/397_CRP-BCR-Baseline-Drive-Allocation-And-Pinning/Implementation Plan CRP-397.md
Authors: Rolf, Claude
Version: 10.8.4
Date: 2026-12-12 20:17:25

---

| File | Change | Serves |
|:---|:---|:---|
| `LCM_Inventory/modules/LcmMacriumAtoms.psm1` (10.2.5 -> 10.2.6) | New atoms `Get-LcmBootTime`, `Get-LcmReferenceVolumeLabel`, `Set-LcmBaselineRecord`, `Get-LcmBaselineRecords` (valid while boot time, drive and label hold; invalid records removed and reported), `Get-/Set-/Clear-LcmBaselinePin`; store `HKCU:\Software\LCM\BcrBaselines` (no elevation). | Q1 A, Q3 A, restart handling |
| `LCM_Inventory/tools/Invoke-MacriumMountWorker.ps1` (10.7.5 -> 10.7.6) | Detach-all loop replaced: occupied candidate drives are kept, the image goes to a free one; none free = stop naming the occupied drives. | Target "several baselines"; Q2 A |
| `LCM_Inventory/tools/Invoke-MacriumDailyBcrBaseline.ps1` (10.2.13 -> 10.2.14) | New `-Drive`, `-Image`, `-Unpin`, `-ListBaselines`; label from D: when not given; selection order -Drive > -Image > pin > newest image by date (notice when not from today); mount only when the selected image has no record, then write the record; one-time adoption of the mount of the previous design from its telemetry; log-based currency, newest-log ranking and fast-path text replaced (superseded comments kept at the end of the file); push-newer notice and `ActMTimeStamp` telemetry kept. | Target clauses 1-5; Q1-Q3 A |
| `LCM_Inventory/tools/Invoke-MacriumBcrReview.ps1` (10.2.7 -> 10.2.8) | Item optional, bare number accepted, state refusal removed (work list 2026-12-10); pass-through of the new parameters; ad-hoc reviews get `scratch/BC_Review/BCR`. | Work list item "BCR at any time" |
| `LCM_Inventory/tools/Mount-MacriumLatestBaseline.ps1` (10.2.3 -> 10.2.4) | Canonical workflow called without `-NewBaseline` (it detached everything); used by `Start-MacriumDailyBackup -Mount`. | Target "never reallocated"; work list item 2 |
| `LCM_Inventory/tools/Invoke-LCM_GoodMorning.ps1` (10.2.7 -> 10.2.8) | `[BASELINE]` lists records and pin and reports records and pin lost by a restart. | Restart handling (Q2) |
| `LCM_Inventory/tests/MacriumBcrReview.Tests.ps1`, `tests/LcmMacriumAtoms.Tests.ps1` | Source-text checks of the replaced design rewritten to the new design (old checks are not authority); new behavioural cases for records, restart, dismount, label and pin. | Exit criteria |
| `LCM_AI/.agents/rules/ReviewCommitGovernancePolicy.md` (10.3.2 -> 10.3.3), `macro-definitions.md` (10.3.2 -> 10.3.3); Claude projections; `AGENTS.md`; `LCM_AI/docs/LCM-Rules-Cross-Reference.md` (10.7.5 -> 10.7.6); `.agents/LEARNED_ADVICE.md`; `translation/CANONICAL_HASHES.md` (drift tool) | RULE-REV-012 (3) pin wording and (4) no remount; BCR macro syntax and rules; quick reference and matrix titles; advice correction with CRP citation. | Rule change line; RULE-AUTH-002; RULE-LCM-021 |

Revision 2026-12-12 00:00:00 evening (content identity, operator Q1 A / Q2 A / Q3):

| File | Change |
|:---|:---|
| `modules/LcmMacriumAtoms.psm1` (10.2.6) | Per-boot record and pin atoms (`Get-LcmBootTime`, `Set-/Get-LcmBaselineRecord(s)`, `Get-/Set-/Clear-LcmBaselinePin`) replaced by `Get-LcmBaselineIdentity`, `Get-LcmMountedBaselines`, `Read-/Save-LcmBaselineCatalog`, `Add-LcmBaselineImage`; `Get-LcmReferenceVolumeLabel` kept. |
| `tools/Invoke-MacriumDailyBcrBaseline.ps1` (10.2.14) | Selection by identity read from the drives; catalog `LCM_Inventory/bcr_baselines.json` (pin, current mounts, image -> identity of those), limited to the current situation; lost pin remounts a known image; seed from HKLM telemetry; first-draft HKCU store removed. |
| `tools/Invoke-MacriumBcrReview.ps1`, `tools/Invoke-LCM_GoodMorning.ps1` | Identity in review metadata; GoodMorning lists identity, image, pin. |
| tests | Identity and catalog cases replace record and pin cases; source-text test follows the new flow. |
| `docs/Requirements.md` REQ-WINV-015, `docs/Implementation.md` 3.4, RULE-REV-012 (3) and its Claude projection | Rewritten for the content identity, both flowcharts redrawn. |

The flowcharts are absorbed into `LCM_Inventory/docs/Requirements.md` (REQ-WINV-015, decision level) and `LCM_Inventory/docs/Implementation.md` section 3.4 (functions and files) in this CRP (RULE-DOC-011; operator 2026-12-12 00:00:00).

## Design considerations

### Analysis (2026-12-12 00:00:00, DOIT; no behavior changed)

Sources: `tools/Invoke-MacriumBcrReview.ps1` (launcher), `tools/Invoke-MacriumDailyBcrBaseline.ps1` (reuse or remount
decision, lines 729-885), `tools/Mount-MacriumLatestBaseline.ps1` (dispatcher), `tools/Invoke-MacriumMountWorker.ps1`
(elevated detach and mount, lines 136-192), `tools/Start-MacriumDailyBackup.ps1 -Mount` (lines 235-255),
`tools/Invoke-LCM_GoodMorning.ps1` (lines 73-77, 422-443). Image detection is disk-based since BUG-402.

| Target clause | Today | Verdict |
|:---|:---|:---|
| Several baselines mounted at once on F: .. I: | The mount worker detaches every candidate drive whose label equals the expected label before each mount (worker 139-169); only a drive it cannot detach survives, as a fallback. | Differs |
| A drive given by parameter is used | No drive parameter exists; `-CandidateDrives` is a list. The letter is chosen by Reflect's mount dialog (first free letter; the AHK script names no letter) [INFERRED]. | Differs |
| Otherwise allocate one for the image selected by backup date (default newest) | Default is the newest completed image of today (BUG-402). An explicit image exists only in dispatcher mode (`Mount-MacriumLatestBaseline.ps1 -ImagePath`); `bcr` has no image or date choice. | Partly |
| An assigned letter is never reallocated, not even at GoodMorning | `bcr` reuses a mounted image only while it counts as current; when a newer image of today exists it remounts (detach all, mount new). GoodMorning prepares the baseline by default (only `-NoBaseline` skips it) through the same decision. `Start-MacriumDailyBackup -Mount` calls `Mount-MacriumLatestBaseline` without `-ImagePath`, which runs the baseline tool with `-NewBaseline` (detach all). This is how the operator's pin of 2026-12-09 00:00:00 (`...-03-03`) was replaced by `...-04-04`. | Differs |
| The only check: volume label of the drive equals that of D: | Label check against a hard-coded `'D4P3-WDB850-D'` (equals D: today, not read from D:). In addition, currency is decided from the mounted `cm_activity.log` against the live log (BUG-348) with a 36 h tolerance, and several mounted candidates are ranked by newest log date (the newest always wins). | Differs |

Rule and advice affected by a redesign: RULE-REV-012 ("MUST NOT silently reuse an older mounted baseline when a newer
completed image exists today; remount or notify") and learned advice "Baseline currency evaluation" (same wording) would
have to say that an explicit operator pin is not silent reuse; learned advice "Prohibition of Baseline Re-Creation /
Re-Launch" already supports the target. A rule edit needs ADMINMODE (RULE-REV-011) and an explicit line in this CRP.

Settled by BUG-402 (removed from the work list scope): the `ImagePath` exit after a remount (mount child output in the
return value) and the missed backup (report parsing).
