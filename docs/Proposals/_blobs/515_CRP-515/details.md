---
CRP-ID: CRP-515
column_name: details
title: "Tool audience TestSupport under Internal"
---
Operator 2026-12-31: add the audience 'TestSupport' under 'Internal', to distinguish check programs run by gates and completion, hidden like Internal. Assignment by who runs the tool, not by the Test- name: user-run checks (TestOneDriveSync, TestUserProfileHealth, TestMacriumBaseline) stay visible; gate steps (TestRepoReadiness, TestReviewCommitGate, TestGuardrail) become TestSupport. To check: repair-era checks still needed (Test-RealRepoProposalCleanup); Test-OneDriveSync.ps1 exists in OneDriveMaintenance and SystemConfiguration (not compared).
