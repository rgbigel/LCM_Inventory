---
CRP-ID: BUG-154
column_name: details
title: "Subsystem Inventory and Rename Engine UTF-8 Mojibake Sanitization and Encoding Hardening"
---
Sanitized historical CP437/OEM Mojibake sequences (Kâ”œâ•che -> KÃ¼che, Tâ”œâ•r -> TÃ¼r, BÃ¼roleuchte, emojis) across data/subsystem_inventory.json, hardened PowerShell and Python UTF-8 stdout/pipeline handling in Update-HaInventory.ps1 and extract_ha_central_registry.py, and preserved clean UTF-8 display names across Invoke-HaRenameCascade.ps1 and Show-HaInventoryApp.ps1 while maintaining slugified ASCII entity IDs.
