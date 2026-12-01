---
CRP-ID: CRP-317
column_name: details
title: "Eliminate Git_Root Escape Fallback Logic for Multi-Workspace and Sandbox Isolation"
---
Remove all hardcoded Git_Root fallback and escape logic (e.g. defaulting to D:\Git_Repositories) from trampolines and scripts to ensure clean multi-workspace and HKLM sandbox isolation.
