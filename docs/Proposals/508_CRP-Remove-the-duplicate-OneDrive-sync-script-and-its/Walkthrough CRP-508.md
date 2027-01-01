# Walkthrough: CRP-508 - Remove the duplicate OneDrive sync script and its launcher

Date: 2026-12-31 11:31:25

- SHA-256 of both scripts equal; `@Repair_Test-OneDriveSync.ps1` moved to the Recycle Bin.
- Catalog rebuilt: its launcher was purged. Implementation document updated.
- 2026-12-31 11:52:42: CmdAdm1.cmd and CmdRolf.cmd (identical in both places) moved to the Recycle Bin; cmdadm resolves to the DoT launcher.
- 2026-12-31 11:58:48: tool extended; temporary-folder test passed (equal copy removable, changed copy not). The list is in
  `Duplicates CRP-508.md`; nothing of it was removed.
- 2026-12-31 12:12:56: procedure (operator): collect all decisions first, act only after the whole list is approved; the operator chooses the final name of duplicates and callers are changed to it. Identical rows pre-marked for deletion.
- Operator 2026-12-31: nothing outside D:\OneDrive\cmd should run something from within it.
- Operator 2026-12-31: may edit the Decision column of the list; a name written there is the name to use. The list is read again before every change to it.
- 2026-12-31 14:06:21: list carried out (operator: approve, permanent delete, no archive). 126 files of `D:\OneDrive\cmd` and 14 of the
  repositories deleted; `cmd\elsewhere.cmd` waits for the Beyond Compare entry. Kept as planned: `activate.ps1` in the
  line-ending skip list, because it also protects the signed scripts of Python environments.

## Closing

### Result

1. One copy of the OneDrive diagnose and repair script with one launcher: met (2026-12-31).
2. The kept script is unchanged and the removed one was byte-identical (SHA-256): met.
3. CmdAdm1.cmd and CmdRolf.cmd removed, cmdadm resolves to the DoT launcher: met.
4. Duplicate list carried out after operator approval: met.

Open points: `cmd\elsewhere.cmd` waits for the Beyond Compare entry to be changed (carried to CRP-528).

### Completion record
Completed: 2027-01-01 09:56:36  
Accepted by: rgbig  
Commits: LCM_Inventory 8723ea29, SystemConfiguration 99043d25f6011bbddd7f83cfb6a94dd230f80ba0, OutlookVBAConversion 7c51176c621275517b8b3d22a35edd0258bd07d6
