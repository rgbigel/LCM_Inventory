# App: 3 - Review Tables Implementation

Module: docs/App#3-ReviewTables/Implementation.md  
Purpose: Modules, routines and tests of review tables.  
Path: LCM_Inventory/docs/App#3-ReviewTables/Implementation.md  
Authors: Rolf, Claude  
Version: 11.0.0  
Status: Authoritative  
Date: 2026-12-31 21:40:58

---

## Constituent Manifest

| Relative Path | Role | Entrypoints | Test Suite |
|:---|:---|:---|:---|
| tools/lcm_review_table.py | table rules, one answer at a time | next, answer, status, show; Table, respond, find_table | tests/test_lcm_review_table.py |

The ShowCM action is `openReviewTable` in `assets/CM_CONTROL_HUB.html`.

## Requirements and tests

| Requirement | Tests |
|:---|:---|
| REQ-RT-001 table | test_lcm_review_table.py |
| REQ-RT-002 choices | test_lcm_review_table.py |
| REQ-RT-003 answers | test_lcm_review_table.py |
| REQ-RT-004 file | test_lcm_review_table.py |
| REQ-RT-005 close | test_lcm_review_table.py |
| REQ-RT-006 entry | (run by hand: `step <ID>`, ShowCM action) |
| REQ-RT-007 see before deciding | test_lcm_review_table.py |
| REQ-RT-008 windows | test_lcm_review_table.py |
| REQ-RT-009 do at once | test_lcm_review_table.py |
| REQ-RT-010 done work | test_lcm_review_table.py |
