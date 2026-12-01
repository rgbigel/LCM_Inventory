---
CRP-ID: CRP-361
column_name: details
title: "DO-Little Local Mode Of do.exe"
---
Operator 2026-11-18: every call goes through do.exe; do.exe runs a request locally when it needs no more rights and no other desktop than the caller has, and uses the daemon only for browser pages, elevation, elevated-to-non-elevated launches and callers without a desktop. Goal intended to be made simpler by CRP-343 (shared decision function); planned back-to-back after CRP-343 segment 2. Includes a window-placement atom (Notepad++ next to VS Code).
