# Workspace Configuration Management (CM) Inventory Dashboard

Module: docs/INVENTORY_DASHBOARD.md
Generated: 2026-12-29 18:46:15
Global Baseline Version: **v11.0.0** (Source: LCM_AI)

---

## 1. Summary Statistics

| Metric | Count | Description |
| :--- | :---: | :--- |
| **Total Directories Audited** | **34** | All child directories of the workspace root |
| **Active Design Workshop** | **1** | LCM_AI (v11.0.0) |
| **CM Repository** | **1** | LCM_Inventory |
| **LCM Governed / Candidates** | **12** | Actively governed under LCM |
| **Elevation Required Repositories** | **9** | Repositories requiring Administrator privileges |
| **Standard Git Repositories** | **12** | Un-onboarded Git repos |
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
| **`AuthorizeMasterUser`** | Git | `main` | `a781cd4` | modified (11 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`BackgroundModifier`** | Git | `main` | `76a922a` | modified (48 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`BGMSAMVInv`** | Git | `main` | `53304f5` | modified (9 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`BootEntryManager`** | Git | `main` | `8365bcc` | modified (7 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`docs`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`General_Tools`** | Git | `main` | `5473c6f` | modified (40 files) | **not-lcm** | - | - | **Admin** | standard-git |
| **`HaSSD06`** | Git | `main` | `ffb73b1` | modified (3 files) | **not-lcm** | - | - | User | standard-git |
| **`HaSSD06_Inventory`** | Git | `main` | `90ad7e4` | modified (2 files) | **not-lcm** | - | - | User | standard-git |
| **`InstallFonts`** | Git | `main` | `4dfb176` | clean | **not-lcm** | - | - | User | standard-git |
| **`LCM_AI`** | Git | `main` | `15744ad` | modified (134 files) | **governed** | v11.0.0 | v11.0.0 | User | active-design-workshop |
| **`LCM_Inventory`** | Git | `main` | `1bafc99c` | modified (427 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | configuration-management |
| **`LCM_Shared`** | Git | `main` | `c549183` | modified (16 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`LCM_Supervision`** | Git | `main` | `0e1e86f` | modified (9 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`LCM_Supervision_Inventory`** | Git | `main` | `a804db6` | modified (7 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`MacriumTemplateUpdater`** | Git | `main` | `1297562` | clean | **not-lcm** | - | - | User | standard-git |
| **`MSG_file_conversion`** | Git | `main` | `9cf23c7` | clean | **not-lcm** | - | - | User | standard-git |
| **`NextBootTray`** | Git | `main` | `a50d19e` | clean | **not-lcm** | - | - | **Admin** | standard-git |
| **`OneDriveMaintenance`** | Git | `main` | `58f4bc3` | modified (15 files) | **not-lcm** | - | - | User | standard-git |
| **`OutlookVBAConversion`** | Git | `main` | `8e9f007` | modified (1 files) | **not-lcm** | - | - | User | standard-git |
| **`ReEnableRadeonRx580`** | Git | `main` | `146561b` | clean | **not-lcm** | - | - | User | standard-git |
| **`Rename_ByContent`** | Git | `main` | `6c1aec3` | modified (3 files) | **governed** | v11.0.0 | v11.0.0 | User | lcm-governed |
| **`RollingCalendar`** | Git | `main` | `55c2062` | modified (5 files) | **not-lcm** | - | - | **Admin** | standard-git |
| **`scratch`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`SystemConfiguration`** | Git | `main` | `dc94320` | modified (113 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |
| **`TimeStamper`** | Git | `main` | `58a8b53` | clean | **not-lcm** | - | - | User | standard-git |
| **`VolumeInventory`** | Git | `main` | `bc1f02c` | modified (9 files) | **governed** | v11.0.0 | v11.0.0 | **Admin** | lcm-governed |

