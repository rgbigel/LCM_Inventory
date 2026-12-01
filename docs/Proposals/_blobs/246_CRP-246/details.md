---
CRP-ID: CRP-246
column_name: details
title: "Consolidate Canonical Rules in LCM_AI and Migrate Root .lcm Subsystem to LCM_Inventory"
---
Consolidates all canonical LCM governance rules into a single authoritative folder in LCM_AI (.agents\rules) and eliminates local variants and redundant sub-junctions where higher-up junctions exist. Migrates all physical code, PowerShell modules (LcmDaemon), desktop services (LcmDesktopDaemon), command wrappers, and tools from D:\Git_Repositories\.lcm into LCM_Inventory, updating system registry startup and PATH. Establishes cross-repo linkage rather than code duplication, and cleans root Git_Repositories to a lightweight governance container.
