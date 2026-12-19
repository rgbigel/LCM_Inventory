# Implementation Plan: BUG-418 - Rules Explorer reader stays open after Print Document (X and reader buttons dead)

Module: docs/Proposals/418_BUG-Rules-Explorer-reader-stays-open-after-Print-Docum/Implementation Plan BUG-418.md
Purpose: Concrete change of BUG-418.
Path: LCM_Inventory/docs/Proposals/418_BUG-Rules-Explorer-reader-stays-open-after-Print-Docum/Implementation Plan BUG-418.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Implemented
Date: 2026-12-19 18:06:02

---

- `tools/Show-Rules.ps1` (10.8.5 -> 10.8.6), afterprint handler: after the reflow (`display none`, read
  `offsetHeight`) the inline display is removed (`style.removeProperty('display')`) instead of set to `flex`, so the
  `open` class alone shows the reader again and `closeModal` can hide it.
