# Walkthrough: CRP-463 - Rules carry number and check status; ShowRules one row per rule; RuleChecks.md retired

Date: 2026-12-27 13:24:21

Path taken:
- 38 named entries and 6 Go entries numbered (RULE-INV, CMD, JSON, PSL, GO); duplicates replaced by references.
- Every entry tagged; the engine reads the tags; `docs/RuleChecks.md` deleted; `ShowRules` one row per rule.
- Review of the bulk-labelled entries: 9 are tagged `unchecked: buildable`, not built.

Evidence: rule-check and display tests pass. The `ShowRules` page was not looked at in a browser.

