# Specification: CRP-449

Module: docs/Proposals/449_CRP-Rename-LCM-Tools-to-General-Tools-Subsystem/Specification CRP-449.md  
Purpose: Rename LCM_Tools to General_Tools Subsystem  
Path: LCM_Inventory/docs/Proposals/449_CRP-Rename-LCM-Tools-to-General-Tools-Subsystem/Specification CRP-449.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-24 17:03:30

```yaml
CRP-ID: CRP-449
Title: Rename LCM_Tools to General_Tools Subsystem
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-24 17:03:30
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Draft written 2026-11-16 00:00:00 from an operator remark, registered 2026-12-24 00:00:00 as suggested (operator: there is no unregistered proposal). Rename LCM_Tools to the subsystem General_Tools, orthogonal split, one physical home per tool, operator-reviewed disposition list. Gate 0 not presented.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 0. Registration Note and Operator Answers

Drafted by Claude on 2026-11-16 00:00:00 from the operator remark: "Using LCM_ prefix when all this was intended to do is to note that they are governed is just wrong." Kept outside the ledger until 2026-12-24 00:00:00, then registered as CRP-449 (operator: there is no unregistered proposal).

Operator answers (2026-11-16 00:00:00):

- Q1 C: folder and repository name `General_Tools`; display name "General Tools".
- Q2 A: proposals stay in the single ledger in `LCM_Inventory`; the subsystem keeps only its own `data/subsystem_inventory.json` (RULE-SUB-002).
- Q3 A: work starts after CRP-339 (both rewrite the governed list and the rules).
- O-1: the split must be orthogonal - LCM-serving tools now in LCM_Tools move into LCM, general tools now in LCM move out.
- O-2: LCM_Shared stays out of this CRP. It may be a misnomer as well, but it is far too limited in scope today (PowerShell atoms only); a separate matter.
- O-3: subsystems always hold their own code; they are only governed (catalogued for CM purposes) in LCM_Inventory. Catalog errors are corrected wherever they are found.
- O-4 (decided, overrides parts of O-3): the subsystem corresponds to the physical home. It stays editable in ShowTools, and an edit requires (performs) a move. Moving to an undefined subsystem is prohibited. Any subsystem may use a component from outside its own range.
- O-4.1: the catalog records both the physical home and the access (link) paths. A link path does not care where it points; the target is always the physical home.
- O-4.2: what is HaSSD06 belongs physically to HaSSD06; logically it is governed by LCM.
- O-4.3: duplications must be eliminated.
- O-4.4: no manual subsystem edits have happened; the current values are best guesses by Antigravity, not operator decisions.
- Weeding (operator idea): use this job to weed out redundant, often partial implementations through a review list with dispositions.

## 1. Problem (measured 2026-11-16 00:00:00)

- The operator counts LCM as LCM_AI, LCM_Inventory, LCM_Supervision (and LCM_Shared as far as it serves LCM). LCM_Tools is a bucket of tools that are only governed by LCM; its prefix says otherwise.
- `tools.db` subsystems: LCM_Inventory 136, LCM_Tools 78, SystemConfiguration 72, HaSSD06 30, LCM_Supervision 3, LCM 1.
- The split does not follow purpose in either direction: LCM_Inventory holds general utilities (file search, port inventory, wake devices, volume ACL repair, text splitting), LCM_Tools holds tools that serve the lifecycle (CRP creation, review intake, junction fixing, reasoning-transcript export for failure analysis).
- **Catalog path is not the physical home.** `LCM_Inventory/tools` holds 241 files, 73 of them symbolic links (63 -> LCM_Tools, 7 -> HaSSD06, 3 -> LCM_Supervision); the catalog records only the link path. 112 rows have a path whose top folder differs from their subsystem.
- **Subsystem code held by LCM_Inventory.** 27 HaSSD06 tools have a path in `LCM_Inventory`; only 7 are links, so about 20 are physical files there (e.g. `Show-HaInventory.ps1`).
- **Redundant copies.** At least four tools exist both in `SystemConfiguration/Source` and in `LCM_Tools/tools`, each catalogued twice under subsystem LCM_Tools (`GoAdm`, `asus-debloater`, `Set-MachineWideExecutionPolicy`, certificate-store search); 4 duplicate short names in total.
- **Subsystem values are guesses.** All 320 rows carry the same `updated_at` (2026-11-13 15:41:21, a bulk sync); per the operator, no value was set manually (O-4.4).
- `LCM_Tools` is named in 127 files (97 in LCM_Inventory, 16 in LCM_AI, 13 in LCM_Tools, 1 scratch; `es.exe content:LCM_Tools`, `.git` excluded, includes data and logs).

## 2. Gate 0 Contract (RULE-GOAL-002)

- **Target State**:
  1. Repository `D:\Git_Repositories\General_Tools` (LCM_Tools renamed, Git history kept) is classified as a subsystem in `inventory.json`, alongside HaSSD06 and SystemConfiguration; it is governed by the LCM rules but is not part of LCM.
  2. It meets the subsystem obligations: tripartite docs, `install/Installation.md` (RULE-SUB-001), `data/subsystem_inventory.json`, `docs/SUBSYSTEM_DASHBOARD.md` and its inventory update tool (RULE-SUB-002).
  3. Its proposals stay in the `LCM_Inventory` ledger (Q2 A); RULE-SUB-008 / RULE-LCM-034 state this explicitly, because General_Tools is no longer an `LCM_*` repository.
  4. The governed LCM list is LCM_AI, LCM_Inventory, LCM_Shared, LCM_Supervision in RULE-SUB-008, RULE-LCM-034, `AGENTS.md` and the cross-reference (RULE-AUTH-002), written into the compact rule set of CRP-339.
  5. **Orthogonal boundary** (O-1): a tool belongs to LCM if it serves the lifecycle - proposals, review/BCR and its baselines, gates, inventory and audit, rules, session continuity, the daemon / DO gateway, the tool catalog, failure analysis; everything usable without LCM belongs to General_Tools.
  6. **Home rule** (O-3, O-4, O-4.2): every tool has exactly one physical home inside the repository (or repositories) of its subsystem; its subsystem value is that home. LCM_Inventory only governs it. Code of a subsystem found inside LCM (e.g. HaSSD06 tools in `LCM_Inventory/tools`) is returned to that subsystem.
  7. **Home and access in the catalog** (O-4.1): each catalog row records the physical home path; access (link) paths are recorded separately and may lie anywhere. A link carries no subsystem meaning. Any subsystem may use a component of another subsystem through a link or a direct call (O-4).
  8. **Subsystem edit = move** (O-4): changing the subsystem in ShowTools moves the file to the new subsystem's repository through one governed move action, updates the home path and keeps every recorded access path working. A move to a subsystem that is not defined (not classified in `inventory.json`) is refused.
  9. **No duplicates** (O-4.3): one physical copy per tool, one catalog row per tool.
  10. **Weeding**: a disposition list covers every tool of LCM_Inventory, LCM_Tools and LCM_Supervision plus every catalog row found wrong elsewhere. Columns: tool, current subsystem, physical home, access paths, proposed home, evidence (duplicate of / partial version of / last use if known), proposed disposition, **operator disposition**. Dispositions: `delete` (junk), `retire`, `combine <A> into <B>`, `keep` (good to use), `move <subsystem>`. Claude pre-fills proposal and evidence; only rows with an operator disposition are applied.
  11. `tools.db` and `DataDesign-Tools.md` (RULE-DOC-012): schema carries the home path and the access paths; no subsystem `LCM_Tools` remains; macros and DoT trampolines follow (RULE-LCM-021).
- **Invariants**:
  - No behaviour change of any kept tool; `combine` keeps the union of the needed behaviour and is tested as such.
  - Every kept or moved tool still starts through its catalog entry (`do.exe`, ToolsExplorer, macros).
  - Nothing from standalone repositories or other subsystems moves into General_Tools.
  - Catalog corrections that follow mechanically from the physical home (subsystem = home, link vs. home) are applied by the tooling, because the current values are guesses (O-4.4); every judgment change (`delete`, `retire`, `combine`, `move`) needs the operator disposition. All changes are logged.
  - Removals follow RULE-DOC-008 (the disposition list is the approval record); comments preserved (RULE-DOC-009); `inventory.json` only through `Invoke-LCM_Audit.ps1` (RULE-EFF-003); `tools.db` schema change only with this accepted CRP (WORKPLAN D-22).
  - Binding core invariant: "Cause no havoc: ask rather than invent or infer, and avoid unnecessary complexity."
- **Exit Criteria**:
  1. Every row of the disposition list has an operator disposition, and every disposition is applied and recorded in the Walkthrough.
  2. `es.exe content:LCM_Tools` finds no live reference (allowed: Git history, logs, archived bundles, this CRP).
  3. `tools.db`: no subsystem `LCM_Tools`; every row's subsystem equals the subsystem of its physical home; no tool with two physical copies or two rows.
  4. ShowTools: a subsystem edit performs the move and keeps the access paths working (live test); an edit to an undefined subsystem is refused (negative test).
  5. Every kept or moved tool passes a `-h` smoke run from its catalog entry; the operator live-tests a sample at Gate 2.
  6. `inventory.json` (via audit) lists `General_Tools` as a subsystem; LCM readiness gates pass in LCM_Inventory and General_Tools.
  7. Rules, `AGENTS.md` and the cross-reference name the new governed list (RULE-AUTH-002).
- **Explicit Non-Goals**: no change to LCM_Shared (O-2); no new features or refactoring beyond `combine` dispositions and the ShowTools move action; no own proposal store for General_Tools; no work before CRP-339 is completed.

## 3. Initial Classification (candidates for the disposition list)

| Group | From -> To | Candidates |
|:---|:---|:---|
| a | LCM_Tools -> General_Tools (stays) | OneDrive repair/test, OneNote export and probes, desktop background / BGInfo, user profile repair, disk / EFI / boot identity / device-path tools, environment and PATH setup, Go environment install, partial/tail file readers, Windows Search toggle, Logitech update kill, cleanup and update cleanup |
| b | LCM_Tools -> LCM_Inventory (O-1) | CreateLCMCRP, LCMReviewIntake, LCMStructureFixPostcleanup, LcmJunctionFixer, LcmRepositoryNamingMigrationStaged, LCMToolsSafeCopy, SyncLCMResearchSnapshot, ExportCopilotReasoningTranscript, ExportAntigravityReasoningTranscript, ExportCopilotSessionHandoff, CopilotReasoningAnalysis, ReasoningAnalysisAuto, CreateContextSnapshot (several probably `retire`) |
| c | LCM_Inventory -> General_Tools | SearchEverything, GetSystemPortInventory, RestoreSystemSettings, DisableWakeDevices, RepairVolumeAcl, SplitTextFile, SafeCopy; borderline: TestExternalTools, InitializeGitWorld, SetGitRoot |
| d | LCM -> owning subsystem (O-4.2) | about 20 HaSSD06 tools physically in LCM_Inventory (e.g. Show-HaInventory); SystemConfiguration copies in LCM_Tools next to the originals in `SystemConfiguration/Source` (eliminate the copy, O-4.3) |
| e | Catalog fixes | duplicate rows per file, link paths recorded as homes, tool AuthorizeMasterUser next to the standalone repository of that name, names with spaces or trailing blanks ("Bad CopyJunctionsOnly", "MigrateWorkspaceCO ") |

## 4. Deferred (not this CRP)

- LCM_Shared: name and scope (operator O-2).
