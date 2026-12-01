---
CRP-ID: BUG-185
column_name: details
title: "Tool Explorer Internal Button Filter Inversion and Empty Catalog Defect"
---
Fix 'Int.' toolbar toggle in lcm-tool-explorer.js to use inclusion semantics (lifting suppression of Intern* items) rather than exclusive filtering, preventing a blank catalog display.
