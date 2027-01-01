---
CRP-ID: CRP-546
column_name: details
title: "SystemConfiguration as its own subsystem with its own inventory"
---
Operator 2027-01-01: SystemConfiguration is a subsystem with its own version (based on the LCM baseline, named in the main documents only) and its own inventory. Tool catalog, launchers (the one DoT), elevation permissions and items stay in LCM_Inventory. The tools of LCM_Inventory exist only there and are reused, not copied. The preview opener and its helper move to LCM_Inventory. An item records the repositories it changes and completion commits them. To confirm: own inventory as a repository SystemConfiguration_Inventory (operator answer "2 - B"). New item because: Operator instruction: register it (2027-01-01).
