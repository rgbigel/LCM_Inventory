---
CRP-ID: BUG-368
column_name: details
title: "Python Intents Record pwsh As Executable"
---
Update-ToolCatalog.ps1 writes executable = pwsh.exe for 60 Python intents (tool_intents); RULE-PY-010 requires the registered interpreter. Found during CRP-361 T6 registration. Also observed (not changed): .reg (12), .lnk (10), .txt (4) intents carry pwsh.exe.
