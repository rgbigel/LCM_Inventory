# Specification: CRP-445

Module: docs/Proposals/445_CRP-Disk-Is-the-Source-of-Truth-Git-Advisory-Rule/Specification CRP-445.md  
Purpose: Disk Is the Source of Truth Git Advisory Rule  
Path: LCM_Inventory/docs/Proposals/445_CRP-Disk-Is-the-Source-of-Truth-Git-Advisory-Rule/Specification CRP-445.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Completed  
Date: 2026-12-24 14:37:01

```yaml
CRP-ID: CRP-445
Title: Disk Is the Source of Truth Git Advisory Rule
Scope: LCM_Inventory
Affected-Repos: LCM_AI, LCM_Inventory, Git_Repositories
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-24 14:37:01
Status: Completed
Plan-State: completed
Progress-State: completed
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-24: promote the accepted learned advice "Local disk first, git is advisory" to a rule (RULE-REV-015): the disk is the only source of truth, Git is advisory and never a gate; hooks always run in full and report; quality checks run by hooks are findings to fix. RULE-AUTH-002 items in the same change set.
- Review: the rule line and this Specification; the Walkthrough holds the check output.

## 2. Gate 0 Contract
### Target State
- The accepted learned advice "Local disk first, git is advisory" (2026-12-09) is a canonical rule: RULE-REV-015 in `LCM_AI/.agents/rules/ReviewCommitGovernancePolicy.md`. Text: the disk is the only source of truth; Git is advisory and never a gate; hooks always run in full and report; quality checks run by hooks are findings to fix.
- RULE-AUTH-002 items in the same change set: `AGENTS.md` quick reference, `LCM_AI/docs/LCM-Rules-Cross-Reference.md`, Content-Since (`lcm_rule_drift.py --update-hashes`), link visibility (`Test-LCMRuleHealth.ps1`).
- The learned advice entry is marked `[RECOGNIZED: CRP-445]` (RULE-LCM-031 stage 1) and retired on acceptance.

### Invariants and Exit Criteria
- `lcm_rule_drift.py`: one rule set, Content-Since consistent; `Test-LCMRuleHealth.ps1` passes; lifecycle check OK.
- No other rule text changes; no tool changes.

### Explicit Non-Goals
- No change to hooks, the link guard or any tool (their alarms simply stop being treated as gates).
