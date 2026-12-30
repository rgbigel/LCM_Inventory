# Walkthrough: BUG-488

Date: 2026-12-30 09:26:20

- 5 of 5 Pester cases; elevated run: only the three image rows differ from the report before; G: shown as Image of D:, the two volumes that cannot be opened as Image, not accessible.
- Documentation impact: none beyond the VolumeInventory README.
- 2026-12-30 09:30:10 (operator): image volumes that cannot be opened are left out; started without rights the script elevates itself through the daemon, so bcdedit runs.
- 2026-12-30 09:31:56 (operator): BCD entries written as partition=C: flag their volume too.
