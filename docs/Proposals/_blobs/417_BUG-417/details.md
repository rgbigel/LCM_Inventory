---
CRP-ID: BUG-417
column_name: details
title: "ShowSupervision and ShowHaInventoryApp open their page from disk instead of through the daemon"
---
Operator 2026-12-19: "ShowSupervisionHub is still not served yet in LCM Home" (earlier: HaSSD06 inventory "not served yet"). Cause: LCM_Supervision/tools/Show-Supervision.ps1 ends with Start-Process <artifact file>; HaSSD06_Inventory/tools/Show-HaInventoryApp.ps1 hands the artifact file path to Invoke-InteractiveDesktop.ps1 (file:// page, not http://127.0.0.1:9876). Both displays are registered standard displays (supervision, ha_inventory) and served by the daemon; LCM Home links work. Fix: open through Open-LcmStandardDisplay like ShowRules.
