# Decisions: CRP-514

Module: docs/Proposals/514_CRP-Repair-the-converted-Python-scripts-that-do-not-pa/Decisions CRP-514.md  
Purpose: One decision per row  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 17:52:39

---

## Findings
- 57 of 99 Python files do not parse (45 in scripts, 12 in scripts/forms). No file imports any of them.
- Causes, mechanical translation leftovers: VBA comment `'` on `If` lines, `Then:`, `=` as comparison, empty blocks, `Debug.Print`, `Case`.
- `convert_code.py` did not produce these files (it only comments VBA lines out), so re-running it would discard the translation in them.
- docs/Requirements.md says the converted scripts are stubs, not promised to run.

| # | Question | Choices | Sugg. | Decision |
|---:|:---|:---|:---:|:---:|
| 1 | Do you still want to use this VBA conversion? | **Y** yes, someday - **P** parked, keep as it is - **N** no, finished with it | P | Y |
| 2 | The 57 files that do not parse | **F** repair so they parse (large, result still will not run) - **M** mark as drafts, leave out of the parse check - **X** delete (VBA sources stay) | M | F |
| 3 | The converter that does not match the files | **K** keep as it is - **X** delete - **D** note the mismatch in the docs | D | K |
| 4 | The repository as a whole | **G** stays governed - **O** take it out of governance | G | G |

## Closer
On `close`: carry out the decisions, run the readiness check, write `## Closing` and open the review.
