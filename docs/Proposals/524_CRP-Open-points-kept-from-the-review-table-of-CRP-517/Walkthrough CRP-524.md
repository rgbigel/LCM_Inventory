# Walkthrough: CRP-524 - Open points kept from the review table of CRP-517

Date: 2026-12-31 21:22:31

1. `-h` of Invoke-LcmProtocol and Remove-LcmShortName fixed; both show help and reject a missing argument.
2. Operator choice A (2027-01-01): URL handlers bootnow / setdefault (HKCU) repointed to NextBootTray; task
   DesktopBGInfo_AutoGenerate repointed to General_Tools (now pwsh 7, through DO -elevated); task
   HaSSD06_BLE_Supervision disabled. Previous values: CRP-524-* files in data/logs/lcm. Not run: the handlers and
   the repointed task.
3. Operator choice (2027-01-01): FileMenu Tools commands 14 and 27 repointed to SystemConfiguration
   tools/Save-Clipboard.ps1 (previous Args in data/logs/lcm/CRP-524-filemenu-*.log). Not run from the menu.
4. Fix-Documentation -h fixed (run). Invoke-MacriumBcrReview accepts the root repository name (parsed, not run).
   Mount-MacriumLatestBaseline: no change; the reported WhatIf failure was corrected by CRP-477 and the parameters it
   passes exist (not run, it would mount).

## Closing

### Result

Met: each named broken thing is corrected (items 1 to 4). Open points: the URL handlers, the repointed task, the
FileMenu entries, the BCR root case and the baseline mount were not run. The carried entries stay open.

### Completion record
Completed: 2027-01-01 09:17:50  
Accepted by: rgbig  
Commits: LCM_Inventory 36dedaa2
