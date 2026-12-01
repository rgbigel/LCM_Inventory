---
CRP-ID: BUG-356
column_name: details
title: "Rules Explorer Has No Refresh Button"
---
Analysis 2026-11-18 (topic A): Show-Rules.ps1 re-reads the rule files on every render, but only F5 triggers a re-render (POST /displays/refresh/rules); the page function refreshRules() has no button, RULE-DSP-003 requires a topbar refresh control. Fix: topbar refresh button calling the refresh, following the Control Hub btnRefresh pattern. Automatic re-render on rule-file changes is a separate CRP (after the JSON retirement).
[merged 2026-11-18 21:30:29] Operator 2026-11-18: the Standard Display status badge ("Current - <timestamp>", assets/lcm-display-freshness.js) is fixed at the bottom right and covers the Tool Explorer actions that show the execution output; place it at the top (inside the page header) so it hides nothing.
