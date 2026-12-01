---
CRP-ID: BUG-245
column_name: details
title: "BCR Foreground Console Window Hygiene and Premature Review Scratchpad Purge"
---
Addresses two Beyond Compare Review (BCR) runtime defects: (1) A visible PowerShell console window pops up in the foreground when BCR is dispatched via the daemon and is left lingering/unclosed; (2) Premature purging of the BC review scratchpad (scratch\BC_Review\CRP-nnn) during Submit-ReviewResult causes Beyond Compare fast-refresh errors (path not found) while BC sessions are still open or other repos in the multi-repo CRP are being reviewed.
