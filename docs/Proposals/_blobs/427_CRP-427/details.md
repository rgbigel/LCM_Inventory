---
CRP-ID: CRP-427
column_name: details
title: "Elevation model correction: tools.admin as primary eligibility, atom check secondary"
---
Follow-up of CRP-422 part 1 (deviation found 2026-12-22). Current behaviour: CRP-343 decides elevation per atom (tool_intents.elevated), tools.admin carries four levels 0 TBD / 1 granted / 2 controlled / 3 admin that never reached the rules (CRP-343 T6); the DO fast path elevates any authenticated command naming a level-3 script without checking the user's admin state; BUG-421 made the 86 level-3 tools (101 trampolines) really elevate. Operator model: tools.admin (Tool Explorer admin column) is the first level: admin-required = eligible for elevation, actual elevation depends on whether the user is an admin; the atom check is a secondary check of a tool's internal calls. Target model (binary column, or binary plus a list of permitted elevated callees) decided only after CRP-422 part 1 is documented (operator Q3 open). Includes the review of the 86 level-3 tools by the operator.
