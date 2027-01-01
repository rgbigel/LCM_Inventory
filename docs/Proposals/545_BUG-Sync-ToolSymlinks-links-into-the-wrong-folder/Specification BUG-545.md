# Specification: BUG-545

Module: docs/Proposals/545_BUG-Sync-ToolSymlinks-links-into-the-wrong-folder/Specification BUG-545.md  
Purpose: Sync-ToolSymlinks links into the wrong folder  
Path: LCM_Inventory/docs/Proposals/545_BUG-Sync-ToolSymlinks-links-into-the-wrong-folder/Specification BUG-545.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 20:59:47

```yaml
CRP-ID: BUG-545
Title: Sync-ToolSymlinks links into the wrong folder
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 20:59:47
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
tools/Sync-ToolSymlinks.ps1 makes its links in LCM_Inventory/tools instead of General_Tools, removes links there that it does not know, would overwrite a file of the same name, and its catalog fallback uses an undefined variable. Found by reading it (row 43 of the CRP-516 table); operator 2027-01-01: fix it immediately. New item because: Operator instruction: fix the row 43 bug immediately (2027-01-01).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
`Sync-ToolSymlinks.ps1` keeps its links in `General_Tools`, as documented.

### Invariants and Exit Criteria
A file that is no link is never replaced; only links into the git root are removed; `-DryRun` changes nothing.
Evidence: `tests/Sync-ToolSymlinks.Tests.ps1` and a dry run on the workspace.

### Explicit Non-Goals
No run that creates links on the workspace. Cause no havoc; ask rather than invent or infer, and avoid unnecessary
complexity.
