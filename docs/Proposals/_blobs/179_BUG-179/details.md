---
CRP-ID: BUG-179
column_name: details
title: "Tool Explorer Alias Omission, Subsystem Override Reversion, and Two-State Finalize Blockade Defect"
---
Restores missing BCR alias and BCR.cmd trampoline for BeyondCompareReview, fixes masterIdx relative path derivation in lcm-tool-explorer.js to prevent collision on duplicate filenames, ensures finalizeTool and revertTool lift in-memory and local storage blockades cleanly, and adds Subsystem/Group/Domain override persistence to tool_catalog_overrides.json in DaemonActionController.
