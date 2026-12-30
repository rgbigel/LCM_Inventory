# Walkthrough: CRP-492 - Set-ExtVolumeLabel: label a Linux ext volume through WSL

Date: 2026-12-30 12:16:58

## Run 2026-12-30 13:26:46 (disk 2, partition 2, Ubuntu 26.04)

- Run 13:17: read os-release; e2label of WSL (Ubuntu 22.04) too old for the file system. The ro,noload mount ran an orphan cleanup and deleted 5 orphan inodes (dmesg 13:20:41): a write the Specification excludes.
- Run 13:21: mount failed, orphan file block 52 bad checksum (dmesg 13:25:59). File system probably damaged by run 13:17; not repaired, awaits operator.
- Changed, not run: blockdev --setro before the mount; tune2fs of the partition as fallback for e2label. Label not written.

## Repair 2026-12-30 13:45:29

- Operator: no partition image (Macrium backup exists); repair it.
- Added -Repair and tools/Repair-ExtVolume.sh (e2fsck of the labelled Linux, copied out with debugfs). Not run: WSL hangs, also after a restart of its service (13:45); a Windows restart is needed.
