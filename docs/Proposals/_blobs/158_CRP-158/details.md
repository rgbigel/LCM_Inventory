---
CRP-ID: CRP-158
column_name: details
title: "CM Control Hub Open Filter Refinement & Universal Column-Qualified Negation Search Engine"
---
Refines CM Control Hub table filtering by updating the Open status filter preset to strictly exclude blocked, failed, and rejected items, implements a full tokenizer supporting field-prefixed and general NOT negation expressions (state:!blocked, !state:blocked, prio:!D, !scope:LCM), generalizes the column-qualified NOT negation search engine into LcmTableEngine (10.0.0) for all LCM standard displays, and updates DisplayStandardsPolicy.md (RULE-DSP-006).
