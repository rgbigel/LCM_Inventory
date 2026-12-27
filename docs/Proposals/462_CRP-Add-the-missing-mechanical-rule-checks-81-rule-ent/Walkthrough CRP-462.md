# Walkthrough: CRP-462 - Add the missing mechanical rule checks (81 rule entries)

Date: 2026-12-27 12:25:11

Path taken:
- Checks added to `tools/lcm_rule_checks.py`; `flake8` for the Python rules.
- Entries without a check carry a reason in `docs/RuleChecks.md`; no entry is left as `no check yet`.
- Decision without the operator: display, history and classification rules are listed as not checked, with the reason.

Evidence: `docs/RuleChecks.md` 213 entries, 0 without status; engine tests pass. Existing violations are warnings.

Operator correction 2026-12-27: the line-ending check is removed; gate 7 repairs line endings silently and never
blocks or warns (also the CRLF part of the `.cmd` check).
