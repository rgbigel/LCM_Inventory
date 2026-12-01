---
CRP-ID: CRP-132
column_name: details
title: "Git-Root Directory Structure Cleanup, De-Duplication, and Hub/Hooks Rationalization"
---
Clean up and rationalize Git-Root .lcm directory structure following tool migration to LCM_Inventory: eliminate duplicate hooks directories (LCM_Inventory/hooks vs LCM_Inventory/tools/hooks), de-duplicate hub infrastructure (LCM_Inventory/tools/hub vs LCM_Inventory), and re-architect the misplaced LCM_Inventory/tools/internal hierarchy safely without breaking desktop shortcuts or daemons.
