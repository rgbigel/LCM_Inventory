---
CRP-ID: CRP-511
column_name: details
title: "DO elevation on request for administrators"
---
Operator 2026-12-31: if elevation is lacking but the user is an administrator, show an LCM dialog that states what the elevation is for and what DO will do, then the Windows elevation prompt (raised by a non-elevated helper: the daemon already runs elevated). Refused: the DO is aborted. Granted: ask the administrator whether to add the atom permission, change it under conditions, then run the elevated DO. Proposed conditions: desktop dialogs only (headless refused); description from the catalog, not the caller; no repeated prompting after a refusal; composite commands stay refused; permanent permission bound to the file content (hash). Changes RULE-ELEV-001.
