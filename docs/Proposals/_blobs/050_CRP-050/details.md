---
CRP-ID: CRP-050
column_name: details
title: "Formalize HaSSD06 Subsystem BC5 Exemption in ReviewCommitGovernancePolicy.md"
---
The HaSSD06 and HaSSD06_Inventory subsystem BC5 review-gate exemption is currently documented only in ACTIVE_CONTEXT.md - an informal context document, not an authoritative rule file. Codify this exemption formally in ReviewCommitGovernancePolicy.md (RULE-REV-001) as a named exception alongside the LCM_Inventory data exemption. Prevents a future agent loading only rule files from incorrectly applying the BC5 gate to HA subsystem changes.
