---
CRP-ID: BUG-353
column_name: details
title: "Bundle Scaffold Repeats Intake Text In All Three Documents"
---
New-LCM_Proposal scaffolds Specification.md, Implementation_Plan.md and Walkthrough.md with the same intake text (Details) and generic filler, which contradicts REQ-WINV-014 (bundle document roles, operator 2026-11-18). Target: Specification gets the intake and a Gate 0 skeleton with the review statement in the Executive Summary; Plan and Walkthrough get a one-line "not written yet" note.
