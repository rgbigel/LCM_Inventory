# Walkthrough: BUG-391 - DoT Trampolines Broken Unmanaged Or Wrongly Launched

Date: 2026-12-01 16:45:53

- 2026-12-29 17:57:14: registry files now open with regedit, shortcuts with start, manual instructions have no launcher (13 launchers changed, 2 of them removed); five dead scan folders removed; integrity check added (LcmDotIntegrity.psm1, 1 Pester case) and run by every catalog update: 2 dangling, 24 unowned. tools.db 362 rows before and after; elevation policy unchanged apart from its time stamp.
- Waiting for the operator: which unreferenced hand-written launchers to delete; the others then become gateway entries.
- 2026-12-29 18:00:04 (operator): DismountMacriumBaseline launcher replaced by the generated one; the dismount tool delegates through do.exe instead of the missing Cmd\run.cmd (tried on the unused letter I: - runs elevated; no drive was dismounted). DoT: 1 dangling, 23 unowned.
- 2026-12-29 18:04:13 (operator, choice A): the handover inside the dismount script removed; elevation is the business of the launcher and the daemon.
- 2026-12-29 18:08:00 (operator: all as proposed): 7 hand-written launchers replaced by generated ones of the same name, 19 deleted, 5 gateways registered; the General_Tools certificate script retired, the SystemConfiguration one is FindKeyContainers. Integrity 0 dangling, 0 unowned; macro primary targets exist; CheckElevation 0 violations; Pester 6 of 6; 366 catalog rows.
- Documentation impact: none (General_Tools only loses a superseded duplicate script).
