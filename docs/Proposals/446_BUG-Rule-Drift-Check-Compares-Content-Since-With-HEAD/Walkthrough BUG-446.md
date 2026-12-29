# Walkthrough: BUG-446 - Rule Drift Check Compares Content-Since With HEAD

Date: 2026-12-24 14:58:19

Not written yet: records the path taken (deviations, decisions made without the operator, issues on the way) and the test evidence during implementation.

## Path Taken and Evidence (2026-12-24 00:00:00)

- `LCM_Inventory/tools/lcm_rule_drift.py` 10.8.7: new `file_revisions` / `accepted_reference`; `expected_content_since` compares with the accepted state of the previous version (oldest revision carrying the newest recorded Version other than the file's own), HEAD only when no other version exists; findings name the basis. Header Implementation Choices (BUG-446) and purpose text corrected.
- `tests/test_lcm_rule_drift.py` 10.8.1: new `test_checkpoint_commit_with_unreviewed_text` (checkpoint with unreviewed text under the old Version, then raise and acceptance: no finding; a kept old Content-Since: one finding).
- `docs/Implementation.md` 10.8.31 section 3.15 updated.
- py_compile 0, flake8 (E9,F63,F7,F82,F401,F541,F841) 0, unittest 6 of 6 OK; live check `lcm_rule_drift.py`: OK with `ReviewCommitGovernancePolicy.md` Version / Content-Since 10.8.11 (CRP-445; the case that failed before).
- Not in scope (operator 2026-12-24: drift check only): the pre-push sync commits the whole LCM_AI disk state, so unreviewed rule text can be pushed before Gate 2 (da59f08); registered as attention item.
