---
CRP-ID: BUG-499
column_name: details
title: "LCM Display Tabs never polls the daemon in Zen: port in match patterns"
---
Finding 2026-12-29 (CRP-414), likely cause, fix not tested: Firefox-based browsers do not accept a port in match patterns. extensions/lcm-display-tabs/manifest.json permissions and TAB_PATTERNS in background.js use http://127.0.0.1:9876/*. Remedy: http://127.0.0.1/* and http://localhost/*, check port 9876 in code, rebuild and reinstall the extension. Awaits operator go.
