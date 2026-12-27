# CRP-423 Inventory R001: LCM_Inventory Lifecycle And Ledger

Module: data/analysis/CRP-423/Inventory-R001.md
Purpose: Inventory of the code units in the CRP-423 scope against the Implementation document (CRP-422 method).
Path: LCM_Inventory/data/analysis/CRP-423/Inventory-R001.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Evidence (run R001)
Date: 2026-12-27

---

## Method
54 code units of tools/ and modules/ selected by name (proposal, lifecycle, review, BCR, completion, publish,
GoodNight / GoodMorning, cohort, ledger, baseline). Missing = the unit name does not occur in Implementation.md.
`lcm_doc_check.py audit` reports 0 gaps for the repository (it accepts a mention in any main document).

## Result
- Missing: 18 units, described in Implementation section 3.20.
- Contradicting, corrected: section 3.1 (command strings; now typed requests), 3.2 (git index part of the commit),
  3.8 (-Force passing every gate; bundle and readiness checks missing).
- Second pass, contradicting and corrected: 2 (Assert-LcmReadiness), 3.4 (-Unpin, unmounting), 4.1 and 4.2
  (disposition, Force, Hub mutation), Requirements REQ-WINV-015 / 017, DataDesign cohort states.
- Deviation marked: cohort state `inactive` (BUG-471).
- Compared only for the terms listed above, not line by line: Architecture, Requirements, DataDesign-Proposals.

## Third pass (2026-12-27)
Line by line: DataDesign-Proposals. By section in scope: Requirements (section 2, REQ-WINV-012..014, 017, 020),
Architecture (sections 1-3). Corrected: table definitions, indexes, views, live review tables, after-git, tool list;
two script names that do not exist; the BCR sequence (commit at completion); REQ-WINV-021 added.
Follow-up: BUG-472. Not compared: sections of the documents outside the lifecycle and ledger scope.
