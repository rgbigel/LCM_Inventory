# Implementation Plan: CRP-492 - Set-ExtVolumeLabel: label a Linux ext volume through WSL

Date: 2026-12-30 12:16:58

Beyond the Specification:
- `General_Tools/tools/Set-ExtVolumeLabel.ps1`: lock the partition before the read-only mount; `tune2fs` of the labelled Linux when `e2label` of WSL is too old; `-Repair` (with `tools/Repair-ExtVolume.sh`); `-Relabel` with `-Label` to replace an existing label (operator 2026-12-30, this changes the refusal of labelled partitions).
- `General_Tools/docs/Implementation.md`: the same.
