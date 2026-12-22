---
CRP-ID: CRP-430
column_name: details
title: "DO binary carries its source version in the PE version resource"
---
Operator 2026-12-22 (BUG-429 review): the DO display shows the PE header of DoT/do.exe, but the binary has no version resource (FileVersion / ProductVersion empty), so the display cannot show the source version (now 10.2.20, the Version reported by /status from daemon.go). Target: every build of src/do embeds the source version (and product name) in the PE version resource, from the one version constant of the source, and the DO display shows it.
