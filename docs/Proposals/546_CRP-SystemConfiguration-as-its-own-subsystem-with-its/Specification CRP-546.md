# Specification: CRP-546

Module: docs/Proposals/546_CRP-SystemConfiguration-as-its-own-subsystem-with-its/Specification CRP-546.md  
Purpose: SystemConfiguration as its own subsystem with its own inventory  
Path: LCM_Inventory/docs/Proposals/546_CRP-SystemConfiguration-as-its-own-subsystem-with-its/Specification CRP-546.md  
Authors: rgbig  
Version: 11.0  
Status: In Progress  
Date: 2027-01-01 21:51:10

```yaml
CRP-ID: CRP-546
Title: SystemConfiguration as its own subsystem with its own inventory
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig
Date: 2027-01-01 21:51:10
Status: In Progress
Plan-State: in_progress
Progress-State: in_progress
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2027-01-01: SystemConfiguration is a subsystem with its own version (based on the LCM baseline, named in the main documents only) and its own inventory. Tool catalog, launchers (the one DoT), elevation permissions and items stay in LCM_Inventory. The tools of LCM_Inventory exist only there and are reused, not copied. The preview opener and its helper move to LCM_Inventory. An item records the repositories it changes and completion commits them. To confirm: own inventory as a repository SystemConfiguration_Inventory (operator answer "2 - B"). New item because: Operator instruction: register it (2027-01-01).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
The line of separation (operator 2027-01-01): `SystemConfiguration_Inventory` describes the PC; `LCM_Inventory`
keeps what describes the method, its repositories and tools. `VolumeInventory` is a tool, neutral to the PC: it describes the current multi-boot setup (Windows, Linux, ...) and stays its own repository. `SystemConfiguration` may reference it. Only one Windows installation is described, the Master; other installations serve as sandbox or for (disaster) recovery and are not described.
`SystemConfiguration` has its own inventory (state and dashboard) in `SystemConfiguration_Inventory`, which names the Master installation it describes (operator 2027-01-01), its
own version with the LCM baseline named in its main documents, and its own documentation. The preview opener lives in
`LCM_Inventory`. A completion commits every repository the item records.

### Invariants and Exit Criteria
Tool catalog, launchers, elevation permissions and items stay in `LCM_Inventory`. A tool of `LCM_Inventory` exists
only there; the subsystem calls it and holds no copy. `LCM_Inventory` does not depend on `SystemConfiguration`.
Evidence: tests, a completion that commits a recorded non-core repository, and an inventory run of the subsystem.

### Explicit Non-Goals
`SystemConfiguration` does not join the LCM core; no second DoT folder, tool catalog, permission store or item ledger.
Describing more than one Master is not built now (operator 2027-01-01: when the case arises); today's gaps in the recorded PC status are not filled by this item. Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.
