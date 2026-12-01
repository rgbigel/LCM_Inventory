---
CRP-ID: BUG-181
column_name: details
title: "Tool Explorer and Control Hub Ergonomics, Window Collision Isolation, Short-Name Renaming, and Lifecycle Defect Remediation"
---
Resolves 8 lifecycle, ergonomics, and window management defects: (1) dark mode Reset button styling with #0d1117 background and red #f85149 text, (2) independent Zen Browser window isolation via --new-window to avoid overwriting active Control Hub tabs, (3) ShowCM short-name persistence with /rename REST daemon endpoint and removal of 3 obsolete trampolines (0 aliases), (4) Subsystem Workspace* to LCM persistence across recompilation by resolving relative path keys in Update-ToolCatalog.ps1, (5) Sidecar candidate filter excluding rejected/deferred proposals, (6) 2-line prominent proposal switcher styled like Complete button, (7) top-line Sidecar Plan State and Status dropdowns with daemon execution, and (8) global 12px scrollbars with overflow-x: scroll.
