---
CRP-ID: BUG-141
column_name: details
title: "Automations with State 'OFF' Incorrectly Render Green Instead of Red"
---
In Show-HaInventoryApp.ps1 under Tab 5 (Automations & Scripts), automations with state 'off' display badge-success (green) instead of badge-danger (red). Remediate by calculating dynamic badge styling based on automation state.
