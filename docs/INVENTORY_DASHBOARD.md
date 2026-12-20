# Workspace Configuration Management (CM) Inventory Dashboard

Module: docs/INVENTORY_DASHBOARD.md
Generated: 2026-12-20 15:24:13
Global Baseline Version: **v10.8.8** (Source: LCM_AI)

---

## 1. Summary Statistics

| Metric | Count | Description |
| :--- | :---: | :--- |
| **Total Directories Audited** | **34** | All child directories under `D:\Git_Repositories\ |
| **Active Design Workshop** | **1** | LCM_AI (v10.8.8) |
| **CM Repository** | **1** | LCM_Inventory |
| **LCM Governed / Candidates** | **12** | Actively governed under LCM |
| **Elevation Required Repositories** | **8** | Repositories requiring Administrator privileges |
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
| **`AuthorizeMasterUser`** | Git | `main` | `a781cd4` | clean | **governed** | v10.8.8 | v10.8.8 | **Admin** | lcm-governed |
| **`BackgroundModifier`** | Git | `main` | `e74b29f` | clean | **governed** | v10.8.8 | v10.8.8 | **Admin** | lcm-governed |
| **`BGMSAMVInv`** | Git | `main` | `53304f5` | clean | **governed** | v10.8.8 | v10.8.8 | User | lcm-governed |
| **`BootEntryManager`** | Git | `main` | `8365bcc` | clean | **governed** | v10.8.8 | v10.8.8 | **Admin** | lcm-governed |
| **`docs`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`HaSSD06`** | Git | `main` | `ffb73b1` | clean | **not-lcm** | - | - | User | standard-git |
| **`HaSSD06_Inventory`** | Git | `main` | `42f13c4` | clean | **not-lcm** | - | - | User | standard-git |
| **`InstallFonts`** | Git | `main` | `4dfb176` | clean | **not-lcm** | - | - | User | standard-git |
| **`LCM_AI`** | Git | `main` | `0723599` | modified (12 files) | **governed** | v10.8.8 | v10.8.8 | User | active-design-workshop |
| **`LCM_Inventory`** | Git | `main` | `5c826a8` | modified (35 files) | **governed** | v10.8.8 | v10.8.8 | **Admin** | configuration-management |
| **`LCM_Shared`** | Git | `main` | `429c4e7` | clean | **governed** | v10.8.8 | v10.8.8 | User | lcm-governed |
| **`LCM_Supervision`** | Git | `main` | `56b1179` | modified (12 files) | **governed** | v10.8.8 | v10.8.8 | User | lcm-governed |
| **`LCM_Supervision_Inventory`** | Git | `HEAD` | `` | modified (8 files) | **governed** | v10.8.8 | v10.8.8 | User | lcm-governed |
| **`LCM_Tools`** | Git | `main` | `5a0fd14` | clean | **not-lcm** | - | - | User | standard-git |
| **`MacriumTemplateUpdater`** | Git | `main` | `1297562` | clean | **not-lcm** | - | - | User | standard-git |
| **`MSG_file_conversion`** | Git | `main` | `9cf23c7` | clean | **not-lcm** | - | - | User | standard-git |
| **`NextBootTray`** | Git | `main` | `a50d19e` | clean | **not-lcm** | - | - | **Admin** | standard-git |
| **`OneDriveMaintenance`** | Git | `main` | `58f4bc3` | clean | **not-lcm** | - | - | User | standard-git |
| **`OutlookVBAConversion`** | Git | `main` | `8e9f007` | clean | **not-lcm** | - | - | User | standard-git |
| **`ReEnableRadeonRx580`** | Git | `main` | `146561b` | clean | **not-lcm** | - | - | User | standard-git |
| **`Rename_ByContent`** | Git | `main` | `6c1aec3` | clean | **governed** | v10.8.8 | v10.8.8 | User | lcm-governed |
| **`RollingCalendar`** | Git | `main` | `5e5bb44` | clean | **not-lcm** | - | - | **Admin** | standard-git |
| **`scratch`** | Non-Git | `-` | `-` | clean | **not-lcm** | - | - | User | non-git |
| **`SystemConfiguration`** | Git | `main` | `268d7c1` | clean | **governed** | v10.8.8 | v10.8.8 | **Admin** | lcm-governed |
| **`TimeStamper`** | Git | `main` | `58a8b53` | clean | **not-lcm** | - | - | User | standard-git |
| **`VolumeInventory`** | Git | `main` | `bc1f02c` | clean | **governed** | v10.8.8 | v10.8.8 | **Admin** | lcm-governed |

