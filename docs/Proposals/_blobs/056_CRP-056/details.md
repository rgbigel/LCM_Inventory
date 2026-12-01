---
CRP-ID: CRP-056
column_name: details
title: "Autonomous Loop-Fencing, Execution Boundaries, and T0 State Recovery Engine"
---
1. PreToolUse turn fence (15 turns default, operator extendable) + loop hash detection. 2. Local-scratch lease tracking (OneDrive sync isolated). 3. Atomic serialization for proposals.json ([System.IO.File]::Replace). 4. T0 watchdog and automatic transition to 'blocked' upon orphaned lease detection. 5. Windows Task governance: all Windows Tasks created by LCM_Backup (events, tool communication) must be registered and governed via LCM_Supervision.
