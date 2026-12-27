# Walkthrough: CRP-461 - BCR baseline commands: one operation each, backup file date, stale unpinned baseline replaced

Date: 2026-12-27 12:13:46

Path taken:
- `-Unpin` replaced by `-UseDrive <X:>`; dates shown and recorded are the backup file's time; RULE-REV-012 changed.
- The unmount runs through DO with `Dismount-MacriumCurrentBaseline.ps1`; the RULE-REV-013 question is asked by BCR first.
- `Invoke-MacriumBcrReview.ps1` and `Invoke-MacriumDailyBcrBaseline.ps1` may call the dismount action (catalog).

Evidence: scripts parse; 33 BCR tests pass; `bcr -ListBaselines` shows backup dates.

Open: `bcr -UseDrive` is not tested live (it unmounts a drive).
