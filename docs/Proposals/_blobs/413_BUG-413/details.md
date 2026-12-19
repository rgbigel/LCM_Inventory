---
CRP-ID: BUG-413
column_name: details
title: "BootIdentity fails at start: missing LCM_Tools Modules LoggingTools.psm1"
---
BootIdentity (LCM_Tools/tools/BootIdentity.ps1, trampoline BootIdentity.cmd) fails at start, also for -h: line 30 imports LCM_Tools\Modules\LoggingTools.psm1, which does not exist (Import-Module error, exit 1). Found 2026-12-19 by Claude while testing the Tool Intents call counters (CRP-410 live test). Not started; operator decides when.
