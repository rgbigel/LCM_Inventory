---
CRP-ID: CRP-156
column_name: details
title: "Standardize HTML Presentation Artifacts to data/artifacts/ & Purge Docs HTML Churn"
---
Relocates all dynamically compiled HTML presentation dashboards from docs/ to data/artifacts/ across all repositories (HaSSD06_Inventory, LCM_Inventory, LCM_Supervision), moves static HTML templates into assets/, purges tracked/stale HTML files from docs/, and updates viewer launchers to prevent Git churn and keep docs/ pure Markdown.
