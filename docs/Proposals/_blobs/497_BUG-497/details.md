---
CRP-ID: BUG-497
column_name: details
title: "Rules: release actions never need a review; move ripe learned advice into the rules"
---
Operator 2026-12-30: (a) if there is learned advice that should be moved into rules, do it with a new BUG. (b) Release actions (like v11) do not ever need a review (RULE-REV-001 / RULE-REV-007). No entry of LEARNED_ADVICE.md carries [->rule] except RULE-LCM-009 pointer on the bundle-documents entry; each accepted entry is to be checked against the rules.
