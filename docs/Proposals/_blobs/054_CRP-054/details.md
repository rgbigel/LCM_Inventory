---
CRP-ID: CRP-054
column_name: details
title: "Clarify LCM_Inventory Tool Governance Scope - Privileged Subsystem Not Exempt from Tool Scrutiny"
---
Clarify in RULE-LCM-004 that LCM_Inventory is a privileged subsystem whose configuration data (inventory.json, dashboards, baselines, logs) is auto-accepted per RULE-EFF-001, but whose tool source code (tools/*.ps1, modules/*.psm1, docs/*.md) is subject to full LCM governance including BC5 review gates and semantic versioning. Current rule language implies entire WI repo is BC5-exempt. Update RULE-LCM-004 to distinguish WI data exemption from WI tool governance scope.
