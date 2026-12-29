# Specification: CRP-397

Module: docs/Proposals/397_CRP-BCR-Baseline-Drive-Allocation-And-Pinning/Specification CRP-397.md  
Purpose: BCR Baseline Drive Allocation And Pinning  
Path: LCM_Inventory/docs/Proposals/397_CRP-BCR-Baseline-Drive-Allocation-And-Pinning/Specification CRP-397.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-12 20:17:25

```yaml
CRP-ID: CRP-397
Title: BCR Baseline Drive Allocation And Pinning
Scope: LCM_Inventory
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 21:43:00
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-09 00:00:00 (Q2 A, low priority): the BCR baseline findings of 2026-12-09 00:00:00 and the operator target design (several baselines on F: .. I:, a drive given by parameter is used, otherwise allocated by backup date, never an assigned letter, volume label check against D:) move out of CRP-358 into this CRP; analysis first, then redesign if the current BCR differs.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
The baseline that a BCR review compares against is chosen by the operator and stays as chosen: several baselines
may be mounted at once on the allowed drive letters (F:, G:, H:, I:); a drive given by parameter is used; otherwise
one is allocated for the image selected by backup date (default: newest); an assigned drive letter is never
reallocated (not even at GoodMorning); the only check is that the volume label of the drive equals that of D:.

### Invariants and Exit Criteria
- Analysis first, no behavior change before it (operator 2026-12-09 00:00:00): how `Invoke-MacriumBcrReview.ps1`,
  `Mount-MacriumLatestBaseline.ps1`, `Start-MacriumDailyBackup.ps1 -Mount` and GoodMorning choose, reuse, dismount
  and remount drives today; redesign only where they differ from the target state.
- RULE-REV-012 / RULE-REV-013 stay: never relaunch an open review window; never dismount a drive with review
  markers without the operator.
- Exit: a review baseline chosen by the operator survives every BCR call and every running mount step; several
  baselines can be mounted side by side.
- Operator decisions 2026-12-12 00:00:00 (after the analysis below): Q1 A - the choice is a stored pin (`bcr -Drive <X:>` or
  `bcr -Image <file|yyyy-MM-dd>`), kept by every BCR, GoodMorning and mount step until `bcr -Unpin`; RULE-REV-012 (3)
  gets the explicit-pin wording (rule change line of this CRP; ADMINMODE at commit). Q2 A - only the operator
  dismounts; BCR lists the mounted baselines and stops when F: .. I: are all in use; a system restart unmounts every
  image, resume from hibernation does not, and both cases are handled. Q3 A - a record (drive -> image, mount time,
  boot time) written at each mount identifies the image; the volume label is read live from D:; the log-based
  currency check (BUG-348 item 6) is retired.
- Operator correction 2026-12-12 00:00:00 (design gap): mounts and unmounts also happen outside LCM, so the record written at an
  LCM mount cannot be the authority. Decision: the baseline is identified solely by its log date, a content of the
  image itself, read from the mounted drive at mount time and whenever needed; no per-mount ID. A mount not done by
  LCM is acknowledged by its log date and overrides older mount data. Open: which log date exactly, pin behaviour
  when its baseline is no longer mounted, store of the image-to-log-date knowledge (Q1-Q3 of 2026-12-12 00:00:00).
  Decided 2026-12-12: Q1 A - identity = timestamp of the last `LCM_Inventory/logs/cm_activity.log` entry inside the
  image; Q2 A - a pinned baseline no longer mounted is mounted again when its image is known, else the pin is cleared
  with a notice; Q3 - a JSON file at the root of LCM_Inventory (`bcr_baselines.json`) that states the current
  situation only and never grows (operator remark: not a log file). This replaces the per-boot record design (Q3 A of
  the morning) and the boot-time restart handling, which the content identity makes unnecessary.
- Rule change line (RULE-GOAL-002 / CRP-339 invariant style): RULE-REV-012 (3) and (4) first bullet and the BCR macro
  in `macro-definitions.md` are revised; learned advice "Baseline currency evaluation" is corrected with a CRP-397
  citation; `AGENTS.md` and the cross-reference follow (RULE-AUTH-002).

### Explicit Non-Goals
- No control of the drive letter Reflect assigns to a new mount (it takes the first free letter); `-Drive` selects a
  baseline that is already mounted.
- No automatic dismount; no change of the dismount tools (RULE-REV-013 guard unchanged).
- DO dispatch of elevated consoles with `NoExit: false` (work list item, RULE-ELEV-005) is not part of this change; it
  stays recorded in the work list for its own item.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## Work List (moved from CRP-358, operator 2026-12-09 00:00:00 Q2 A)

- `Invoke-MacriumBcrReview.ps1` cannot pin an operator-chosen baseline: every `bcr` remounts the newest image of the day
  (RULE-REV-012 reading). Operator 2026-12-09 00:00:00 chose the first image of the morning (`...-03-03.mrimgx`, 10:42) as the
  review baseline for BUG-393 / CRP-358 while a newer one (`...-04-04.mrimgx`, 20:36) existed; it was mounted with
  `Mount-MacriumLatestBaseline.ps1 -ConfirmMount -ImagePath`. Needed: an explicit baseline choice the launcher keeps.
- `Start-MacriumDailyBackup.ps1 -ForceNewBackup -Mount -NoLaunchReview` (via DO, elevated) created `...-04-04.mrimgx` but
  mounted it late: about 10 minutes after the image was written, after the operator-chosen `...-03-03` had been remounted
  explicitly (21:0x check: F: and the registry show `...-04-04`). A running `-Mount` step silently replaced the baseline the
  operator had chosen (correction of the first reading `did not mount it`, 2026-12-09 00:00:00).
- DO dispatched that elevated command with `NoExit: false`; RULE-ELEV-005 requires elevated consoles to stay open.
- Analysis (operator 2026-12-09 20:49:00, target design of the BCR baseline; do not change the behavior before the
  analysis): several baselines may be mounted at once on the allowed drive letters (F:, G:, H:, I:). When BCR is told by
  a parameter which drive to use (e.g. G:), it uses that drive; otherwise it allocates one for the image selected by
  backup date (default: newest). It NEVER allocates a drive letter that is already assigned, not even at GoodMorning;
  it only checks that the volume label of the drive (e.g. F:) equals the label of D:. If the current BCR does not work
  this way, it needs a redesign. To analyze: how Invoke-MacriumBcrReview.ps1, Mount-MacriumLatestBaseline.ps1,
  Start-MacriumDailyBackup.ps1 -Mount and GoodMorning choose, reuse, dismount and remount drives today.
- BCR invocation (operator 2026-12-10 00:00:00, `bcr crp-398` / `bcr 398` refused): BCR can be run at any time, with or without
  an item. The ID is only a title for the BC window: a bare number (`bcr 398`) is accepted like `CRP-398`, and the
  lifecycle-state refusal ("requires verified or in_review; found suggested", `Invoke-MacriumBcrReview.ps1` line 98)
  is removed; lifecycle bookkeeping applies only where a Gate 2 disposition is recorded.

## Analysis

The analysis of 2026-12-12 00:00:00 is in the Implementation Plan, section "Design considerations" (REQ-WINV-014: design material does not belong in the Specification).
