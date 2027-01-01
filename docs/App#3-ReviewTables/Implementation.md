# App: 3 - Review Tables Implementation

Module: docs/App#3-ReviewTables/Implementation.md  
Purpose: Modules, routines and tests of review tables.  
Path: LCM_Inventory/docs/App#3-ReviewTables/Implementation.md  
Authors: Rolf, Claude  
Version: 11.0.1  
Status: Authoritative  
Date: 2027-01-01 09:48:32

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
| REQ-RT-018 Reset | test_lcm_review_page.py (test_marks_are_independent_and_leave_the_decisions); filters by hand |
| REQ-RT-019 work lists and tabs | test_lcm_review_page.py (test_a_tool_row_is_left_for_after_closing); tabs by hand |
| REQ-RT-020 self-reload | (run by hand: change the page while it is open) |
| REQ-RT-021 next step on a row | test_lcm_review_page.py (test_a_row_names_the_open_table_of_its_item) |
| REQ-RT-022 look closer | test_lcm_review_page.py (test_look_closer_is_asked_at_once) |
| REQ-RT-023 Hide undecided | test_lcm_review_page.py (test_hide_undecided_hides_only_those_and_still_blocks_close) |
| REQ-RT-024 Unarchive | test_lcm_tool_actions.py (test_unarchive_brings_the_script_back_and_refuses_a_second_time), test_lcm_review_page.py (RestoreDocumentedTest) |
| REQ-RT-017 documents in view | test_lcm_review_page.py (test_documents_raises_the_preview_window) |
| REQ-RT-016 line choices | test_lcm_review_page.py (test_marks_are_independent_and_leave_the_decisions, test_a_hidden_line_is_not_processed_and_unhide_clears_only_h) |
| REQ-RT-015 Implement | test_lcm_review_page.py (test_implement_asks_for_shown_d_rows_and_close_waits) |
| REQ-RT-014 page filters and repositories | test_lcm_review_page.py |
| REQ-RT-013 open points | test_lcm_open_rows.py |
| REQ-RT-012 item states | test_lcm_review_table.py (test_state_column_follows_the_ledger) |
| REQ-RT-011 reference tables | test_lcm_tool_actions.py (test_rename_with_references_changes_nothing_then_applies_the_table) |
