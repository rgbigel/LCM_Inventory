# Walkthrough: CRP-527 - Move settled advice into the rules and shorten worklist and memory at publish

Date: 2027-01-01 08:39:36

- Rules: INV-023, INV-024, LCM-036, EFF-011 added; JSON tool catalog fallback removed (ELEV-006, EFF-008,
  macro-definitions, two rationale documents, WORKPLAN); quick reference and cross-reference updated.
- LEARNED_ADVICE: 20 entries removed that a rule guarantees.
- Continuity files: 61 open entries carried verbatim into CRP-524; settled ones dropped. Copilot and Antigravity
  blocks untouched.
- Claude memory: pointer-only files deleted (copy in the session scratchpad); the open-matters note is deleted after
  the rule is accepted.
- Decided without the operator: which entries count as settled or as covered by a rule (visible in BCR).
- Evidence: lcm_rule_drift.py OK after --update-hashes; Test-LCMRuleHealth.ps1 run.

## Closing

### Result

1. Met: four rules present, drift check OK.
2. Met: no rule file names tool_catalog.json.
3. Removed advice entries and dropped worklist entries are for the operator to check in BCR.
4. Partly: the open-matters note remains until acceptance.

Open points: delete that note after acceptance; tools that still read a JSON catalog were not searched.

### Completion record
Completed: 2027-01-01 08:47:53  
Accepted by: rgbig  
Commits: Git_Repositories 2a0e2da, LCM_AI cd3e71c, LCM_Inventory f414a140
