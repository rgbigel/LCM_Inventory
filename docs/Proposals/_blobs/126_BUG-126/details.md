---
CRP-ID: BUG-126
column_name: details
title: "Show-CmControlHub PowerShell 5.1 ConvertTo-Json Recursion Lock & Runtime pwsh Delegation Guard"
---
Show-CmControlHub.ps1 suffered from an indefinite execution hang when invoked under Windows PowerShell 5.1 due to ConvertTo-Json -Depth 6 recursion lock over the large nested docsCache dictionary, combined with the lack of an automatic pwsh.exe runtime enforcement guard.
