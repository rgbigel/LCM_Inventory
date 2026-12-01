---
CRP-ID: BUG-113
column_name: details
title: "Enforce Admin Elevation and Process Restart Notification for System Environment Variables"
---
Ensures setting Git_Root (and system-level environment variables) is strictly elevated to ADMIN context, broadcasts environment change, and warns operator that running processes (Antigravity IDE, terminals, Explorer) must be restarted to take effect.
