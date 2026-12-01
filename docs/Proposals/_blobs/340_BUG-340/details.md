---
CRP-ID: BUG-340
column_name: details
title: "New-LCM_Proposal Placeholder Slug and Version Defects"
---
Scaffolded plan/walkthrough placeholders are unmarked and pass gates; bundle slug silently cut at 50 chars; lcm_version read from audit inventory.json instead of .agents/version.json.
[merged 2026-11-18 13:19:26] From BUG-353 (withdrawn, merged 2026-11-18): the scaffold repeats the intake text and generic filler in all three bundle documents, contrary to REQ-WINV-014 (bundle document roles). Specification gets the intake, a Gate 0 skeleton and the review statement in its Executive Summary; Plan and Walkthrough get a one-line "not written yet" note.
