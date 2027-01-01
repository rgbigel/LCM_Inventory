---
CRP-ID: BUG-542
column_name: details
title: "Push requalification: retry does not retry and skipped failures are recorded as PASS"
---
Faults in LCM_Inventory/modules/LcmPushRequalification.psm1 (RULE-DEC-005), used by Invoke-LCM_Push.ps1 and Invoke-LcmPushRequalification.ps1. Found by reading the code on 2027-01-01, not reproduced by a run.
1. Invoke-RemediationStep: "Retry" returns retried_ok without running the failed step again.
2. Steps 2 and 3 print PASSED and record Status PASS in the audit receipt after a failure was skipped.
3. Step 2 checks only changed *.ps1/*.psm1/*.psd1 files, and checks encoding only for a byte-order mark. New item because: Fault in the publish pipeline, no open item has this goal (CRP-516 is tool cleanup); operator asked to record it (2027-01-01).
