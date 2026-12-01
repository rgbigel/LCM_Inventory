---
CRP-ID: BUG-205
column_name: details
title: "Control Hub numeric priority filter crash"
---
Normalize numeric and legacy letter priority values before Control Hub filtering, sorting, and rendering to prevent JavaScript toUpperCase failures.
