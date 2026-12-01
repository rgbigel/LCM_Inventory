---
CRP-ID: BUG-388
column_name: details
title: "Trampolines Start pwsh With NoExit"
---
Operator 2026-11-20 (live test): generated trampolines (Update-ToolCatalog, e.g. DoT/LCMPush.cmd, DoT/ProposalAction.cmd) start pwsh -NoExit, leaving a nested shell; trampolines hold no logic that needs debugging, so no -NoExit. Minor; fixed after the 10.8.4 push.
