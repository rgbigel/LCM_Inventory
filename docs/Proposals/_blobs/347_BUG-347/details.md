---
CRP-ID: BUG-347
column_name: details
title: "DO Go Daemon Accepts Browser Commands Without CRP-309 Guard"
---
Security regression of the Go port (src/do, 2026-11-11): the running elevated daemon (do.exe daemon, task LCM_DesktopDaemon_rgbig, RunLevel Highest) executes any POST to /execute, /api/execute, /action, /api/action without caller check; the CRP-309 PowerShell gateway (LcmTokenVault, LcmSecurityGateway) was not ported. handleExecute parses any Content-Type as JSON and checks no Origin, so a preflight-free cross-site POST from a local browser page can run commands as Administrator. Operator 2026-11-17: top priority.
