# Workspace Configuration Management (CM) Inventory Dashboard

Module: docs/INVENTORY_DASHBOARD.md
Generated: 2026-12-31 14:23:45
Global Baseline Version: **v11.0.0** (Source: LCM_AI)

---

## 1. Summary Statistics

| Metric | Count | Description |
| :--- | :---: | :--- |
| **Total Directories Audited** | **34** | All child directories of the workspace root |
| **Active Design Workshop** | **1** | LCM_AI (v11.0.0) |
| **CM Repository** | **1** | LCM_Inventory |
| **LCM Governed / Candidates** | **24** | Actively governed under LCM |
| **Elevation Required Repositories** | **11** | Repositories requiring Administrator privileges |
| **Standard Git Repositories** | **0** | Un-onboarded Git repos |
| **Non-Git Component Folders** | **5** | Non-Git folders (git.ignoredRepositories) |
| **Retired Legacy Baselines** | **2** | Workspace_AC, Workspace_GC |

---

## 2. Comprehensive Repository CM Matrix

| Repository Name | Git Status | Branch | HEAD SHA | Working Copy | LCM Status | Absorbed Ver | Current Ver | Elevation | Classification |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **`.agents`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | parent-infra |
| **`.claude`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`.copilot`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | parent-infra |
| **`.git`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`.githooks`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`.github`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | parent-infra |
| **`.venv`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | parent-infra |
| **`.vscode`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | parent-infra |
| **`AuthorizeMasterUser`** | Git | `main` | `e8c3702` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`BackgroundModifier`** | Git | `main` | `b0f58d8` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`BGMSAMVInv`** | Git | `main` | `b94b4b3` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`BootEntryManager`** | Git | `main` | `296401c` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`docs`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`General_Tools`** | Git | `main` | `238711d` | modified (22 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`HaSSD06`** | Git | `main` | `c4674e9` | modified (1 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`HaSSD06_Inventory`** | Git | `main` | `8a218a4` | modified (1 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`InstallFonts`** | Git | `main` | `fc5965a` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`LCM_AI`** | Git | `main` | `6e8676d` | modified (5 files) | **governed** | v11.0.0 | v11.0.0 | User | active-design-workshop |
| **`LCM_Inventory`** | Git | `main` | `e5dbafff` | modified (58 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | configuration-management |
| **`LCM_Shared`** | Git | `main` | `650fbbc` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`LCM_Supervision`** | Git | `main` | `41c40fb` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`LCM_Supervision_Inventory`** | Git | `main` | `49abab5` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`MacriumTemplateUpdater`** | Git | `main` | `1297562` | modified (3 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`MSG_file_conversion`** | Git | `main` | `9cf23c7` | modified (3 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`NextBootTray`** | Git | `main` | `a50d19e` | modified (2 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`OneDriveMaintenance`** | Git | `main` | `eae4f2f` | modified (1 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`OutlookVBAConversion`** | Git | `main` | `43222fc` | modified (6 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`ReEnableRadeonRx580`** | Git | `main` | `146561b` | modified (2 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`Rename_ByContent`** | Git | `main` | `2ab7944` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`RollingCalendar`** | Git | `main` | `b173911` | modified (1 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`scratch`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`SystemConfiguration`** | Git | `main` | `83adb47` | modified (7 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`TimeStamper`** | Git | `main` | `52df757` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`VolumeInventory`** | Git | `main` | `c28b8cb` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |

