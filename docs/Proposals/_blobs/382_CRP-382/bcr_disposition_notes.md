---
CRP-ID: CRP-382
column_name: bcr_disposition_notes
title: "Live Data For Standard Displays From SQLite Views"
---
CRP-382 segments 1-4 (operator acceptance 2026-12-19): live data for the standard displays. S4: Tool Explorer, Tool Intents, Atoms, Home and Strategies read live data from the data service (views tool_catalog, intents, atoms, home, strategies; render only on a format change, registry format_paths, daemon 10.2.16); ShowToolIntents and ShowStrategies open through the daemon. S1-S3 were published with BUG-418. Segments 5-6 and the open items continue in CRP-419.
