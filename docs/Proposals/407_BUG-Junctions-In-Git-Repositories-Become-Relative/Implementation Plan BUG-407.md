# Implementation Plan: BUG-407 - BUG: Junctions In Git_Repositories Become Relative Symlinks

Module: docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Implementation Plan BUG-407.md  
Purpose: Concrete steps of BUG-407.  
Path: LCM_Inventory/docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Implementation Plan BUG-407.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Progress  
Date: 2026-12-14 17:44:09

---

1. Test on `LCM_Inventory\.agents`: delete the junction (`.Delete()`, RULE-PS-018), create the symlink `..\LCM_AI\.agents`, check content and Git status.
2. Scan `Git_Repositories` breadth-first (not descending into links or `.git`), replace every junction whose target lies inside the root by a relative directory symlink (target relative to the link's parent); root `.venv` in a second pass.
3. Same scan on the mounted baseline `G:\Git_Repositories`, mapping `D:\Git_Repositories\...` targets into the image root.
4. Fix `-Immediately`: `identity_history` as one event object; bundle and document rename to the BUG identity (`Rename-LcmProposalBundleToBug`); `BUG:` title registers a BUG; intake prefix out of the slug (`ProposalManager.psm1`).
5. Link-creating tools to relative symlinks, checks accept both kinds and resolve relative targets (list in the Specification open items); LCM_Tools utilities by one mechanical conversion (`ConvertTo-LcmLinkTarget`, `Resolve-LcmLinkTarget` per file).
6. Rules: RULE-REV-008 item 7 and dependent wording; adapters, hashes, quick reference, cross-reference, `CLAUDE.md`, WORKPLAN.
7. `.gitignore` entries for links without trailing slash; temporary exclude entries removed.
8. Main documentation of every touched repository (RULE-DOC-011 (5)); LCM_Inventory Implementation section 3.9.
9. Verify: drift, lifecycle, documentation audit, parse, flake8, targeted Pester suites, smoke tests.

Tools: one-off scratch scripts (`Convert-JunctionsToSymlinks.ps1`, `Convert-LinkTools.ps1`, `Fix-LinkIgnores.ps1`; session scratchpad, not permanent tools).
