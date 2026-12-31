---
CRP-ID: BUG-520
column_name: details
title: "One CRP can be shown in two preview windows"
---
Operator 2026-12-31: two open preview windows for CRP-511; this must not happen. A single bundle file opened by Open-InIdePreview.ps1 goes to the shared files window, while Show CRP (-ByFolder) opens a window per bundle. Fix: a file of a proposal bundle always goes to the window of its bundle.
