---
CRP-ID: BUG-148
column_name: details
title: "HA_Inventory Navigation Failure on 'Back to Subsystems' Button"
---
In Show-HaInventoryApp.ps1, clicking 'Back to Subsystems' fails with 'File not found SHOW_LCM.html' when history.back() has no stack. Implement robust multi-tier navigateBackToSubsystems handler with relative path fallback and REST daemon dispatch.
