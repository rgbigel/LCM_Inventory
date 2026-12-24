---
CRP-ID: CRP-445
column_name: details
title: "Disk Is the Source of Truth Git Advisory Rule"
---
Operator 2026-12-24: promote the accepted learned advice "Local disk first, git is advisory" to a rule (RULE-REV-015): the disk is the only source of truth, Git is advisory and never a gate; hooks always run in full and report; quality checks run by hooks are findings to fix. RULE-AUTH-002 items in the same change set.
