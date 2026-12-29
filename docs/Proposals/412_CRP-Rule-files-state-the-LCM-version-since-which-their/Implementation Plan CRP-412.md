# Implementation Plan: CRP-412 - Rule files state the LCM version since which their rule text is unchanged

Module: docs/Proposals/412_CRP-Rule-files-state-the-LCM-version-since-which-their/Implementation Plan CRP-412.md
Purpose: Concrete changes of CRP-412.
Path: LCM_Inventory/docs/Proposals/412_CRP-Rule-files-state-the-LCM-version-since-which-their/Implementation Plan CRP-412.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Implemented
Date: 2026-12-19 20:31:52

---

- `LCM_Inventory/tools/lcm_rule_drift.py` (10.8.5): `rule_body`, `content_since_history`, check (finding 5),
  `--update-hashes` sets Content-Since against HEAD, `--fill-content-since` first fill; missing line reported only for
  new files before the fill (no LCM_AI commit blocked meanwhile).
- `LCM_Inventory/tests/test_lcm_rule_drift.py` (new): 5 tests.
- Rule change (ADMINMODE on): RULE-DOC-003 item 3 in `.agents/rules/DocumentationStandardsPolicy.md`; Claude adapter,
  `docs/LCM-Rules-Cross-Reference.md`, root `AGENTS.md` quick reference (RULE-AUTH-002).
- First fill: every canonical rule file and adapter projection (42) gets `Content-Since` after `Version:`; the header
  line is a physical change, so each file got one patch step and the current Date; adapters cite the new canonical
  version (`+ CRP-412`); hash table rewritten.
- `LCM_Inventory/docs/Implementation.md` (10.8.18): section 3.15.
- Rules Explorer column for Content-Since: left out, as the Specification allows (Explicit Non-Goals: optional); the rule text the Rules Explorer shows already carries the line.
- The tool, its test and the RULE-DOC-003 text rode with the BUG-420 completion (operator 2026-12-19 00:00:00); the fill is
  committed with this item.
