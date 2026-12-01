---
CRP-ID: CRP-118
column_name: details
title: "Automated Privilege-Aware Tool Execution CLI Interceptor Engine"
---
Closes the execution intent gap for RULE-ELEV-006 by providing a standardized CLI and agent dispatcher (Invoke-PrivilegedTool.ps1) and aligning trampoline .cmd elevation logic. Ensures admin-required tools are automatically intercepted and routed to the Session 1 daemon bridge without blocking or degrading in un-elevated shells.
