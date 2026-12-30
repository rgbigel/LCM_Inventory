---
CRP-ID: BUG-503
column_name: details
title: "VolumeInventory: volumes with the same serial number get the same disk and partition number"
---
Found 2026-12-30 in the VolumeInventory output: X: was listed as disk 1 partition 2 like C:. Get-Partition: C: = disk 1 partition 2, X: = disk 5 partition 1. Both volumes have serial CC7D3542. Get-PartitionMetaBySerial in VolumeInventory/src/VolumeInventory.ps1 keys partition data by volume serial and keeps the first partition per serial, so X: receives the data of C:. Proposed correction: join by volume access path (drive letter / volume GUID), serial only where unambiguous.
