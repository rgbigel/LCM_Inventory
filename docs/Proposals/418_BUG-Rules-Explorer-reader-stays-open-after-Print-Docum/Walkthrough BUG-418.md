# Walkthrough: BUG-418 - Rules Explorer reader stays open after Print Document (X and reader buttons dead)

Module: docs/Proposals/418_BUG-Rules-Explorer-reader-stays-open-after-Print-Docum/Walkthrough BUG-418.md
Purpose: Path taken and test evidence of BUG-418.
Path: LCM_Inventory/docs/Proposals/418_BUG-Rules-Explorer-reader-stays-open-after-Print-Docum/Walkthrough BUG-418.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Verified
Date: 2026-12-19 18:06:02

---

## 1. Path Taken

- First reproduction attempts without printing (headless Edge and Zen 1.27b, real pointer clicks): the reader's X,
  Escape, the print dialog's X and Cancel and the preview's "Exit Preview" all worked; the operator then named the
  sequence: Print Document -> cancel -> X does not close, other reader buttons dead, theme button works.
- Reproduction (headless Zen, `window.print` stubbed to fire `beforeprint` / `afterprint`): after Print Document the
  reader carried an inline `display: flex`; after the X its class was closed, but the computed display stayed `flex`
  and the active rule was cleared (`activeModalRule = null`: Print Document, Edit and Copy return early; the theme
  button needs no rule). Cause: the afterprint handler of `Show-Rules.ps1` ends its reflow with
  `overlay.style.display = 'flex'`.

## 2. Test Evidence

| Check | Result |
|:---|:---|
| `Parser::ParseFile` `tools/Show-Rules.ps1` | 0 errors |
| Render through the daemon (`POST /displays/refresh/rules`) | Current, 1068 ms; artifact carries the fix |
| Inline script of `data/artifacts/SHOW_RULES.html` (`vm.Script`) | OK |
| Zen, afterprint fired (cancelled dialog) | before the fix: after X computed display `flex`, inline `flex`; after the fix: inline empty, after X computed display `none` |
| Zen, afterprint not fired | after X computed display `none` (inline style never set) |

## 3. Operator Live Test

- ShowRules in Zen, open a rule (e.g. DisplayStandardsPolicy.md), Print Document, cancel; then X closes the reader;
  open it again: Print Document, Edit in Notepad++, Copy work. Result 2026-12-19: operator "418 ok now".
