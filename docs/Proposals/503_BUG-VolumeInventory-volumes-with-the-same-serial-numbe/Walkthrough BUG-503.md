# Walkthrough: BUG-503 - VolumeInventory: volumes with the same serial number get the same disk and partition number

Date: 2026-12-30 18:20:28

- `VolumeInventory/src/VolumeInventory.ps1` 10.0.3: `Get-PartitionMetaByDevice` (QueryDosDevice of each volume path) replaces the lookup by serial; `Get-VolumeSerialHex` removed.
- Parse errors: 0. Pester: 12 passed, 0 failed (one new test for equal serials).
- Elevated run through the DO gateway: X: listed as disk 5 partition 1, C: as disk 1 partition 2, both serials still CC7D3542.
- `tools/Invoke-ElevatedTest.ps1` was refused elevation by the daemon; the tests ran un-elevated.
- Operator 2026-12-30: X: is an old temporary restore that received the wrong serial; give it a non-conflicting one after the fix.
