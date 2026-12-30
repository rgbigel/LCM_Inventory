---
CRP-ID: CRP-492
column_name: details
title: "Set-ExtVolumeLabel: label a Linux ext volume through WSL"
---
Operator 2026-12-30: create a script, grant it elevation for itself only and run it: attach the disk to WSL, read the Linux name and version from the partition (read only), set it as ext label with e2label, detach. Invariants: refuses boot or system disks, non-Linux partitions and partitions that already carry a label; the only write is the label; the disk is always detached.
