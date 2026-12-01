---
CRP-ID: CRP-131
column_name: details
title: "Remediation of Redundant Rules Junction Loop in LCM_Inventory"
---
Remediate redundant NTFS directory junction in LCM_Inventory where .agents/rules points to Git_Repositories/LCM_Inventory/.agents/rules, creating an unnecessary loop and duplicate review traversal.
