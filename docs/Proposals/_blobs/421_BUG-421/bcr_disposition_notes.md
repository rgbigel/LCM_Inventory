---
CRP-ID: BUG-421
column_name: bcr_disposition_notes
title: "BUG: Admin trampolines loop because DO -elevated runs non-elevated"
---
BUG-421: DO refuses an -elevated request it does not elevate (status REFUSED, exit 1) instead of running it non-elevated; admin trampolines dispatch their tool (the elevated atom), never themselves, with -noexit and the DO exit code (no more window loop); elevated asynchronous starts without null-device stdin (consoles stay open, RULE-ELEV-005) and brought to the foreground. DO daemon 10.2.19, client 10.2.10, elevation.go 10.2.12, winutil.go 10.2.6, Update-ToolCatalog 10.8.17; 101 trampolines regenerated; Implementation 10.8.21, Requirements 10.8.14, Security 10.8.2. Operator live tests passed 2026-12-21 (GoAdm window opens elevated, in front, stays open).
