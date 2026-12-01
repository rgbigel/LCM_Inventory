---
CRP-ID: BUG-149
column_name: details
title: "Add-ons & Packages Status and Semantic Update State Display"
---
In Show-HaInventoryApp.ps1 under Tab 4 (Add-ons & Packages), software update entities reported state 'off' (meaning up-to-date) which was displayed as red OFF badges. Reclassify categories, extract version pairs, and render semantic badges (Up to date, Update Available, Running).
