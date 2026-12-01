---
CRP-ID: CRP-005
column_name: details
title: "Enable Configurable Target Path Parameter in Show-CmdFolderAnalysis.ps1"
---
Add -Path parameter (with default 'D:\OneDrive\cmd') to tools/Show-CmdFolderAnalysis.ps1, supporting dynamic analysis of arbitrary script directories (e.g. D:\@cmd, D:\OneDrive\cmd\@Repair, staging paths), updating CLI parameter binding, help banner, existence checks, and dynamic HTML report header.
