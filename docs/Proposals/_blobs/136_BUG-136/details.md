---
CRP-ID: BUG-136
column_name: details
title: "Show-Actions ToolName Log Filter and Silent Editor Failure"
---
Show-Actions terminates without launching editor when filtered with -ToolName ShowActions because the utility searches for ShowActions-*.log (which does not exist for the reader tool itself), causing early exit before editor dispatch.
