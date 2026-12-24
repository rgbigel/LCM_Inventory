---
CRP-ID: BUG-446
column_name: details
title: "Rule Drift Check Compares Content-Since With HEAD"
---
lcm_rule_drift.py takes HEAD as the reference for Content-Since; a checkpoint commit that carries unreviewed rule text (pre-push sync da59f08, CRP-445) makes the check refuse the correct Content-Since 10.8.11. Fix: the reference is the accepted state of the previous version (oldest revision carrying it; a version raise marks an acceptance), not HEAD (RULE-REV-015).
