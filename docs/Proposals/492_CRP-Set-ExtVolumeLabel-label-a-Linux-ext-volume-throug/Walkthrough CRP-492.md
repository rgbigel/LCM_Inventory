# Walkthrough: CRP-492 - Set-ExtVolumeLabel: label a Linux ext volume through WSL

Date: 2026-12-30 12:16:58

## Run 2026-12-30 13:26:46 (disk 2, partition 2, Ubuntu 26.04)

- Run 13:17: read os-release; e2label of WSL (Ubuntu 22.04) too old for the file system. The ro,noload mount ran an orphan cleanup and deleted 5 orphan inodes (dmesg 13:20:41): a write the Specification excludes.
- Run 13:21: mount failed, orphan file block 52 bad checksum (dmesg 13:25:59). File system probably damaged by run 13:17; not repaired, awaits operator.
- Changed, not run: blockdev --setro before the mount; tune2fs of the partition as fallback for e2label. Label not written.

## Repair 2026-12-30 13:45:29

- Operator: no partition image (Macrium backup exists); repair it.
- Added -Repair and tools/Repair-ExtVolume.sh (e2fsck of the labelled Linux, copied out with debugfs). Not run: WSL hangs, also after a restart of its service (13:45); a Windows restart is needed.

## Relabel test 2026-12-30 19:04:36 (operator request, disk 2, partition 2)

- The partition already had the label, so `-Relabel` (with `-Label`) was added; without it a labelled partition is still refused.
- Before: full Macrium image of the disk, verified (418352D3AD9ADFB3, 18:52).
- 18:57 `Ubuntu_26.04.1_L` -> `Ubuntu_26.04.1_X`, 19:00 back to `Ubuntu_26.04.1_L`; both exit 0, disk detached and online again.
- Each run paused about 3 minutes after attaching the disk, before the label was read; cause not established.
- The file system was not checked with e2fsck afterwards. `-Repair` has not been run.
