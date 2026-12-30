---
CRP-ID: CRP-490
column_name: details
title: "VolumeInventory recognizes Linux file systems (ext, btrfs, xfs), read only"
---
Operator 2026-12-30: VolumeInventory recognizes Linux file systems, read only: ext2/ext3/ext4, btrfs and xfs, with volume label.
Finding: disk 2 (OCZ-VERTEX4) partition 2, 119.12 GB, GPT type 0fc63daf-8483-4772-8e79-3d69d8477de4 (Linux filesystem data) shows no file system in Windows; the type alone does not say which file system.
Target: detection by superblock magic (ext 0xEF53 at byte 1080, xfs "XFSB" at byte 0, btrfs "_BHRfS_M" at byte 65600) within the existing elevation of VolumeInventory.ps1; report file system and label.
Invariants: the partition is opened for reading only; nothing is ever written to it. An unrecognized or unreadable partition is reported as unknown, never guessed.
Non-goals: mounting, reading files, BootIdentity changes.
