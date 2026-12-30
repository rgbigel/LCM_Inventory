# Workspace Configuration Management (CM) Inventory Dashboard

Module: docs/INVENTORY_DASHBOARD.md
Generated: 2026-12-30 09:10:38
Global Baseline Version: **v11.0.0** (Source: LCM_AI)

---

## 1. Summary Statistics

| Metric | Count | Description |
| :--- | :---: | :--- |
| **Total Directories Audited** | **34** | All child directories of the workspace root |
| **Active Design Workshop** | **1** | LCM_AI (v11.0.0) |
| **CM Repository** | **1** | LCM_Inventory |
| **LCM Governed / Candidates** | **14** | Actively governed under LCM |
| **Elevation Required Repositories** | **11** | Repositories requiring Administrator privileges |
| **Standard Git Repositories** | **10** | Un-onboarded Git repos |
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
| **`BackgroundModifier`** | Git | `main` | `e594ada` | modified (6 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`BGMSAMVInv`** | Git | `main` | `b94b4b3` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`BootEntryManager`** | Git | `main` | `296401c` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`docs`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`General_Tools`** | Git | `main` | `c8224b9` | clean | **not-lcm** | - | - | **Admin** | standard-git |
| **`HaSSD06`** | Git | `main` | `c4674e9` | clean | **not-lcm** | - | - | User | standard-git |
| **`HaSSD06_Inventory`** | Git | `main` | `8a218a4` | clean | **not-lcm** | - | - | User | standard-git |
| **`InstallFonts`** | Git | `main` | `4dfb176` | modified (4 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`LCM_AI`** | Git | `main` | `0ecf6a8` | modified (4 files) | **governed** | v11.0.0 | v11.0.0 | User | active-design-workshop |
| **`LCM_Inventory`** | Git | `main` | `38377e20` | modified (3 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | configuration-management |
| **`LCM_Shared`** | Git | `main` | `85fbab2` | modified (5 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`LCM_Supervision`** | Git | `main` | `41c40fb` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`LCM_Supervision_Inventory`** | Git | `main` | `49abab5` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`MacriumTemplateUpdater`** | Git | `main` | `1297562` | clean | **not-lcm** | - | - | User | standard-git |
| **`MSG_file_conversion`** | Git | `main` | `9cf23c7` | clean | **not-lcm** | - | - | User | standard-git |
| **`NextBootTray`** | Git | `main` | `a50d19e` | clean | **not-lcm** | - | - | **Admin** | standard-git |
| **`OneDriveMaintenance`** | Git | `main` | `eae4f2f` | clean | **not-lcm** | - | - | User | standard-git |
| **`OutlookVBAConversion`** | Git | `main` | `43222fc` | clean | **not-lcm** | - | - | User | standard-git |
| **`ReEnableRadeonRx580`** | Git | `main` | `146561b` | clean | **not-lcm** | - | - | User | standard-git |
| **`Rename_ByContent`** | Git | `main` | `2ab7944` | clean | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`RollingCalendar`** | Git | `main` | `b173911` | clean | **not-lcm** | - | - | **Admin** | standard-git |
| **`scratch`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`SystemConfiguration`** | Git | `main` | `fe8144c` | clean | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`TimeStamper`** | Git | `main` | `58a8b53` | modified (9 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`VolumeInventory`** | Git | `main` | `34a2284` | modified (1 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |

