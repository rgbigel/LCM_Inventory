---
CRP-ID: CRP-180
column_name: details
title: "Tool Explorer Ergonomics: Column Realignment, Bulk Finalize, and Precompiled Dynamic Taxonomy Options"
---
Realigns Tool Explorer to 11-column layout (# / ToolName / Actions & Modes / Subsys / Role / Description / Category / Audience / Env. / Admin / NoExit), simplifies blocked indicator to standalone red ⛔ symbol, styles Reset (red) and Set (green) buttons, introduces SetAll bulk unblock header action, extracts and persists precompiled taxonomy options to tool_explorer_options.json with + New... dynamic addition via daemon POST /add_explorer_option, and enforces permanent horizontal scrollbar with overflow-x: scroll and min-width 1800px.
