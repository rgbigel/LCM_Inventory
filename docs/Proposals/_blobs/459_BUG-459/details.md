---
CRP-ID: BUG-459
column_name: details
title: "Python tool launchers lose the exit code"
---
Test of CheckElevation 2026-12-27: the generated .cmd launcher of a Python tool ends with endlocal and no exit /b, so a caller sees exit code 0 (the check returns 3). Fix in the generator (tools/Update-ToolCatalog.ps1) and rebuild the launchers.
