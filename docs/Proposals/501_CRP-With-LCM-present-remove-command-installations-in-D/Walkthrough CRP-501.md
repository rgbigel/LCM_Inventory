# Walkthrough: CRP-501 - With LCM present, remove command installations in D:\OneDrive\cmd after individual confirmation

Date: 2026-12-30 15:07:20

- 19 scripts of groups A and B moved to the Recycle Bin. `Invoke-ReasoningAnalysisAuto.ps1` stays until the operator decides on the
  `ar` command files that call it.
- `ReplaceByJunction`: the `General_Tools` script already covers the `cmd` copy; nothing imported.
- `RelocateJunctions`: the `General_Tools` file and the `cmd` file were texts that write themselves to `cmd`, with broken code inside.
  Repaired; `-WhatIf` and a real retarget of a temporary junction passed. `-Undo` not tested.
- Incident: a test run of the unrepaired file overwrote `D:\OneDrive\cmd\RelocateJunctions.ps1`; restored byte for byte from the
  mounted image of 2026-12-30 09:23 and checked (SHA-256, date 2026-10-16).
- `ReasoningAnalysis`: imported as `AnalyzeReasoning` with alias `ar`; only `-h` was run.
- Operator 2026-12-30 confirmed: ar.cmd, AnalyzeReasoning.cmd, ReasoningAnalysis.cmd, Invoke-ReasoningAnalysisAuto.ps1, RelocateJunctions.ps1 and ReplaceByJunction.ps1 moved to the Recycle Bin.
