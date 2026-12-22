---
CRP-ID: CRP-435
column_name: details
title: "Open the selected Beyond Compare file in the running IDE preview"
---
Operator 2026-12-22: new feature from an operator-supplied suggestion, implemented in SystemConfiguration and known to LCM (catalogued tool, Tool Explorer, documented in the LCM_Inventory tool catalog). A Beyond Compare "Open with" command opens the selected file (typically .md) in the running IDE (VS Code Insiders or Antigravity IDE) with --reuse-window and switches Markdown files to the rendered preview. Script SystemConfiguration/Source/Open-InIdePreview.ps1 (operator: SystemConfiguration). Open decisions: preview mode (full tab Ctrl+Shift+V or side Ctrl+K V), behaviour when no IDE runs. Full suggestion and corrections in the bundle specification.
