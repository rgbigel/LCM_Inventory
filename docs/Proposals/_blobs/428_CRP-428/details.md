---
CRP-ID: CRP-428
column_name: details
title: "Tool Explorer audience model: Internal as a stored audience value"
---
Follow-up of CRP-422 part 1 (deviation found 2026-12-22). Current behaviour: tools.audience holds only User / Developer; the Internal dropdown selection is derived in assets/lcm-tool-explorer.js from audience, category, group or domain starting with "intern" plus the Int. button (3 tools match). Operator 2026-12-22: LCM-internal CM machinery (e.g. Get-LcmRuntime, lcm_*.py) is Internal, its privileges LCM-defined; Developer mainly belongs to SystemConfiguration. Target: one audience column with All / Internal / User / Developer semantics and reassigned tools; decided after CRP-422 part 1 is documented.
