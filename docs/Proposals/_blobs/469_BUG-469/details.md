---
CRP-ID: BUG-469
column_name: details
title: "Cmd folder analysis writes to a temporary folder that is cleaned"
---
Show-CmdFolderAnalysis wrote into the root tools folder, which the commit guard rejects. Operator 2026-12-27: choose a temporary target folder that is cleaned regularly.
