# Specification: BUG-503

Module: docs/Proposals/503_BUG-VolumeInventory-volumes-with-the-same-serial-numbe/Specification BUG-503.md  
Purpose: VolumeInventory: volumes with the same serial number get the same disk and partition number  
Path: LCM_Inventory/docs/Proposals/503_BUG-VolumeInventory-volumes-with-the-same-serial-numbe/Specification BUG-503.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 18:24:48

```yaml
CRP-ID: BUG-503
Title: VolumeInventory: volumes with the same serial number get the same disk and partition number
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 18:20:28
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Found 2026-12-30 in the VolumeInventory output: X: was listed as disk 1 partition 2 like C:. Get-Partition: C: = disk 1 partition 2, X: = disk 5 partition 1. Both volumes have serial CC7D3542. Get-PartitionMetaBySerial in VolumeInventory/src/VolumeInventory.ps1 keys partition data by volume serial and keeps the first partition per serial, so X: receives the data of C:. Proposed correction: join by volume access path (drive letter / volume GUID), serial only where unambiguous.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Every volume is listed with the disk and partition number of its own partition, also when volume serial numbers are equal.

### Invariants and Exit Criteria
- Partition data is matched by NT device name.
- With C: and X: carrying the same serial, X: is listed on its own disk.
- The VolumeInventory tests pass.

### Explicit Non-Goals
- The naming of mounted-image volumes (still matched to the original by serial) is not changed.
