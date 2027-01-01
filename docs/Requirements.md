# Requirements Specification: Workspace Inventory & Configuration Management Engine

Module: docs/Requirements.md  
Purpose: Normative technical requirements, environmental prerequisites, safety boundaries, and compliance constraints for LCM_Inventory.  
Path: LCM_Inventory/docs/Requirements.md  
Authors: Rolf, LCM_AI Engine, Claude  
Version: 11.0.2
Status: Authoritative Requirements  
Date: 2027-01-01 10:17:45

---

## 1. Environmental Prerequisites & Platform Constraints

1. **PowerShell Runtime**: Must execute on **PowerShell 7.4+ (`pwsh`)** with `Set-StrictMode -Version Latest` and `$ErrorActionPreference = 'Stop'`. Windows PowerShell 5.1 is prohibited.
2. **Operating System**: Windows 11 64-bit with NTFS file system supporting directory symbolic links (workspace links, relative targets; Windows Developer Mode or SeCreateSymbolicLinkPrivilege to create them) and volume mount points.
3. **Execution Privilege**: Default un-elevated (User) context. Tools requiring administrator privileges must route through `Start-ScriptProcessElevated.ps1` with the non-auto-close invariant (`RULE-ELEV-001` - `006`).
   Status 2026-12-22 00:00:00 (CRP-422 Part 1): elevation goes through the DO gateway (`DoT/do.exe -elevated`, RULE-ELEV-006);
   `Start-ScriptProcessElevated.ps1` is not used; requirements in REQ-WINV-016 and REQ-WINV-019.
4. **Encoding & Line Endings**: UTF-8 without BOM, CRLF line endings, 2-space JSON and Markdown indentation (`INVARIANT-RULES`).
   Status 2026-12-22 00:00:00 (CRP-422): LF line endings; CRLF only for `*.cmd`, `*.bat`, ANSI `*.reg` and VBA exports
   (INVARIANT-RULES newline-lf, canonical since BUG-365).
5. **Build Requisites of `DoT/do.exe` (CRP-430)**: the Go toolchain (`go`) and go-winres (`go-winres`,
   `go install github.com/tc-hib/go-winres@v0.3.3`) `MUST` be registered in the tools.db table `runtimes`; every build
   `MUST` embed the source version of `src/do` as FileVersion and ProductVersion in the PE version resource, and
   GET `/status`, `do -v` and that resource `MUST` report the same version.
6. **Editor extensions**: VS Code Insiders `SHOULD` have the extensions listed in install/Installation.md (Mermaid, Claude Code, PowerShell, Python with Pylance, Go).
7. **Temporary Item Cleanup (CRP-448)**: GoodNight `MUST` remove items of `LCM_Inventory/scratch` older than 7 days
   together with the temporary items and links that only they use; Inventory administration data (ledger, tool
   catalog, inventory, review receipts, logs, SQL projections) `MUST NOT` be deleted or changed by it; backup copies `MUST` be removed after the next push and the scratch items of a
   pushed proposal at once; cohort review folders `MUST` stay while any cohort is open; items in use (scheduled task, remaining link, open
   review) and everything outside `scratch` `MUST NOT` be removed. What an unfinished proposal refers to (every state
   except pushed, rejected, withdrawn, superseded: e.g. suggested, held, in review, completed but not published)
   `MUST NOT` be removed, whatever its age.

---

## 2. Normative Invariants & CM Governance Rules

### REQ-WINV-001: Review Gate Enforcement (`RULE-REV-001`)
- No automated tool or AI assistant `MAY` commit changes to Git repositories without explicit operator visual review through the Macrium BCR flow (`Invoke-MacriumBcrReview.ps1` and the Beyond Compare 5 `_LCM` profile).
- Direct invocation of `git commit` outside the review runner is strictly prohibited during interactive development.
- The Tool Explorer's Rename and Archive `MUST NOT` change anything while something refers to the script, unless the
  operator proceeds explicitly; the references `MUST` be decidable one by one (CRP-529).
- The ShowCM action that releases a held item `MUST` read "Resume" (CRP-530).
- Completion and publication asked by an AI agent `MUST` be confirmed by the operator at the screen (CRP-535), or be
  covered by a session ticket of that agent process (CRP-540).
- The review table page `MUST` be a registered standard display (CRP-534).
- The review table page `MUST` name its choice letters in the header and use the canonical palette (CRP-537).
- The workspace `MUST` have one Next Step with an open ticket, written only by GoodNight from the operator's statement;
  GoodMorning `MUST` report it and flag a host block with its own (CRP-385).
- Every lifecycle action `MUST` have one name; a removed word `MUST` be refused with the name to use, and
  `GoodNight -Push` `MUST` push without publishing (CRP-531).
- GoodNight `MUST` correct statements of the current LCM version in the session continuity files that differ from
  `LCM_AI/.agents/version.json`, before its checkpoint commit (BUG-526).
- Checkpoint commits (`RULE-REV-001` item 7, CRP-406 revision 1) are no review action: GoodNight and the push bookkeeping commit record the disk state of every repository with changes, `MUST` declare themselves to the hook (`LCM_COMMIT_KIND=checkpoint`) instead of skipping hooks, and `MUST NOT` change lifecycle state, review status or versions.
- A preview (`-Preview`) MUST NOT change the ledger.

### REQ-WINV-002: Audit Receipt Generation & Persistence (`RULE-REV-003`)
- Every approved commit `MUST` produce an immutable audit receipt in `LCM_Inventory/data/reviews/review_<Repo>_<timestamp>.json`.
- Receipts must record repository name, target branch, commit hash, commit message, and changed file paths.

### REQ-WINV-003: Single Source of Truth for Proposals (`RULE-LCM-001`)
- All change requests, bug fixes, and feature proposals `MUST` be registered in `LCM_Inventory/data/proposals/proposals.db`.
- Proposals must contain: unique integer `id`, `title`, `state`, `origin_repo`, `priority`, and formal `plan_path`.
- **Legacy Backward Compatibility Guard**: When parsing legacy proposals, imported historical records, or external CRPs where `origin_repo` is absent or null, tools and consumers `MUST NOT` throw runtime exceptions or break proposal ingestion. They `MUST` fallback gracefully to `'LCM_Inventory'` (or root repository context) and log a non-fatal warning for metadata backfill.

### REQ-WINV-004: Workspace Audit & Drift Detection (`RULE-EFF-001`)
- `Invoke-LCM_Audit.ps1` `MUST` inspect all LCM-governed repositories under `Git_Repositories`, assessing:
  - Git repository validity and current branch.
  - Working tree dirty state (clean vs uncommitted changes).
  - Tracking status (ahead/behind remote origin).
  - Absorbed LCM baseline parity against `GlobalLCMVersion`.
  - Rule link health: `<repo>\.agents` is a relative directory symlink to `LCM_AI\.agents` (RULE-REV-008 item 7).

### REQ-WINV-005: Lockstep Multi-Repository Push (`RULE-LCM-013`)
- `Invoke-LCM_Push.ps1` `MUST` conduct pre-push validation (Gemini rules export and tool catalog synchronization).
- It `MUST` iterate across all ahead repositories, execute `git push origin <branch>`, log structured audit records to `logs/cm_activity.log`, and transition completed proposals to `pushed`. A completed proposal `MUST NOT` become `pushed` while one of its repositories (origin plus completed review obligations) still holds local commits; a `-Repositories` list narrower than those repositories `MUST` widen to them (lockstep; repositories held until LCM convergence excepted; CRP-406 revision 2). A repository with commits but without a remote `MUST` get a private GitHub remote (owner of the `LCM_Inventory` remote) created by the push, whose first push sets the upstream; held repositories excepted (operator 2026-12-15 00:00:00, CRP-406 revision 3). A remote without upstream `MUST` get it with the push. `-OverwriteRemote` `MUST` replace a remote history only for explicitly named repositories outside the LCM core (operator decision per case) and `MUST` refuse the LCM core (CRP-406 revision 4). Publish is not push: every `PUBLISH` `MUST` pass the general readiness check (`Test-GeneralReadiness.ps1`, own files only) for each repository before its remote is created or pushed; a failing repository `MUST NOT` be published (RULE-LCM-013 item 4).
- **Directional Lockstep Invariant (`LCM_Shared` <-> `LCM_Inventory`)**: Any code, atom, or documentation change in `LCM_Shared` updates its repository version and commit hash, which `MUST` be reflected in `LCM_Inventory` (`inventory.json`). Therefore, pushing `LCM_Shared` without simultaneously pushing `LCM_Inventory` is prohibited. Conversely, pushing `LCM_Inventory` in isolation is valid for routine inventory data, audit receipts, and telemetry commits, *unless* an inventory tool change or contract update modifies/inspects `LCM_Shared`, which again couples both in lockstep.

### REQ-WINV-006: Runtime Presentation Artifact Isolation (`RULE-DSP-008` / `CRP-156`)
- All generated HTML dashboard reports, document viewers, and temporary interactive tables `MUST` be written to `data/artifacts/` or `data/staging/`.
- Generated HTML runtime views `MUST NOT` be committed to repository `docs/` directories.

---

## 3. UI/UX Display Standards Compliance

All interactive viewers in `LCM_Inventory` (such as `Show-LcmControl.ps1`, `Show-LCM_InventoryApp.ps1`, `Show-LCM_Readiness.ps1`) `MUST` conform to [`DisplayStandardsPolicy.md`](../../LCM_AI/.agents/rules/DisplayStandardsPolicy.md):
1. **Canonical Token Architecture**: Must inherit styles from `StandardTableDisplay.css` (Glassmorphic dark mode, hsl custom properties).
2. **Double-Row Sticky Table Headers**: Row 1 for column titles and multi-column sorting; Row 2 for live filter inputs.
3. **Action Logging Drawer**: Must provide collapsible floating audit drawer capturing all desktop dispatches with timestamps and exit codes.
4. **Desktop Dispatch Routing**: Must invoke native applications via background runners without terminal focus stealing (`RULE-PS-012`).
5. **Horizontal Scrolling (CRP-363)**: When the window does not show all columns of a table, the table area `MUST` scroll horizontally with its scroll bar inside the visible window (table area bounded to the window height); no column may be clipped without a way to reach it.
6. **Home Page And Hierarchy (CRP-410)**: Every standard display is registered once (table `standard_displays`) and reachable from the home page `ShowHome` (`/`, `/home`), grouped by subsystem and ordered by significance; a display that needs outside settings first is called up through its caller page. A click on a display name on the home page does what its call-up does. Back `MUST` lead to the registered parent display (a top-level display to its subsystem group on the home page), not to the browser history.
7. **Display Contract (CRP-390)**: Every standard display `MUST` follow one contract: one theme choice for all displays (`localStorage` `lcm_theme`, light by default, `RULE-DSP-002`; a change applies to every open display), the canonical light palette (`RULE-DSP-001`) and a readable dark palette; one group of standard controls at the right end of the header with one label set in the order Theme, Print, Refresh, Help, Back (Back not on the home page); a header that stays visible while the content scrolls (frozen); compact layout; tables with filter drop-downs in the column headings where the columns hold values to choose from; preview areas that use the available height; every action control shows its execution output. `tools/lcm_display_contract_check.py` checks the mechanical part of the contract on every registered display; readability, contrast and layout stay a live test.
8. **Item Views In The Browser History (CRP-381)**: An item view inside a display (a CRP or cohort selected in the Control Hub, the documents of a repository and one document in the Inventory Explorer, a rule file in the Rules Explorer) `MUST` have its own URL and page title naming the item, so the browser history lists it; opening that URL `MUST` show the item (deep link) and browser Back `MUST` return to the previous view. Displays open in the Windows default browser; LCM `MUST NOT` choose, override or check the browser. Open on the home page opens the display in a new tab; the home page stays.
9. **Open Display Tab To The Front (CRP-414)**: Opening a standard display through LCM (`Open-LcmStandardDisplay`, the `Show*` macros) while it is already open in a browser tab, also a background tab, `MUST` switch to that tab (loading the asked URL when it differs) and bring its window to the front instead of opening a new tab, provided the browser extension LCM Display Tabs is installed (prerequisite, `install/Installation.md`); without it the display opens in a new tab as before, never an error. The extension `MUST` read or change only tabs of the daemon's own address. When Edge is the default browser or has an open window, the check `MUST` also verify the extension in Edge, and an Edge variant that works the same way `MUST` be available (operator 2026-12-20 00:00:00).

---

## 4. Constituent Module Inspection & Contract Governance Tools [Draft Concept]

Status (CRP-473): REQ-WINV-007 and REQ-WINV-008 are dropped: `Show-Contracts.ps1`, `Show-Interfaces.ps1` and `Show-Modules.ps1` were not built. Their text is kept as the former concept and binds nothing. REQ-WINV-009 and REQ-WINV-010 are not affected.

> [!NOTE]
> **Draft Status Warning**: This section represents an exploratory architectural working concept and is **currently NOT the authoritative source of truth**. It defines planned inspection tools hosted and versioned by `LCM_Inventory` to audit external satellite modules (such as `LCM_Shared`).

### REQ-WINV-007: Contract Verification Engine (`ShowContracts`) - dropped (CRP-473)
- `LCM_Inventory` `MUST` host `Show-Contracts.ps1` (`ShowContracts`) to inspect, visualize, and verify public contract specifications, schema invariants, parameter assertions, and return-type expectations across constituent modules.
- It `MUST` audit consuming repositories for contract adherence and detect drift between declared contracts and consumer usage.

### REQ-WINV-008: Interface & Module Structure Discovery (`ShowInterfaces`, `ShowModules`) - dropped (CRP-473)
- `LCM_Inventory` `MUST` host `Show-Interfaces.ps1` (`ShowInterfaces`) to enumerate exported PowerShell functions, cmdlets, classes, and parameter bindings across workspace modules.
- `LCM_Inventory` `MUST` host `Show-Modules.ps1` (`ShowModules`) to map manifests (`.psd1`), root scripts (`.psm1`), dependency trees, and load order hierarchies.

### REQ-WINV-009: Granular Atom Inventory (`ShowAtoms`)
- `LCM_Inventory` `MUST` host `Show-Atoms.py` (`ShowAtoms`) to catalogue pure, reusable atomic functions ("Atoms") with their test coverage, Pester test links, and consumption metrics.
- Status 2026-12-15 00:00:00 (CRP-363): `ShowAtoms` exists as `tools/Show-Atoms.py` for the atoms of the tool store (`tools.db`): each atom with its elevation, the owning tool and its level as text, intent keys, permitted callers, the callers found by the call scan and open CRP-343 consistency conflicts. The catalogue of atomic functions with test coverage above stays a draft concept.

### REQ-WINV-010: Constituent Component Version Registry
- `LCM_Inventory` `MUST` maintain an authoritative registry (`inventory.json`) recording the exact versions, commit hashes, and dependency states of all external satellite modules (e.g., `LCM_Shared`), while allowing each satellite module repository to maintain its own independent source code versioning lifecycle.

<!-- FixDocumentation: CRP-196 Requirements -->
### REQ-WINV-011: Scoped Documentation Reconciliation

`FixDocumentation` MUST default to dry-run, accept only explicit CRP/BUG
identifiers, and apply only declared fenced payloads. Applied changes MUST carry
provenance, produce an operational receipt, and undergo BCompare review before
commit.
<!-- /FixDocumentation -->

### REQ-WINV-012: Recovery Lifecycle, Cohort, and Review Contract

- The authoritative current lifecycle representation MUST be the flat
  `state`/`state_reason` pair. `state_reason` records why the current state
  applies; it is not a second state axis.
- Existing history MUST remain immutable. Newer lifecycle events MUST append
  forward-only records and may add transition, cohort, reviewer, test-scope,
  and delta metadata without rewriting prior records.
- CRP bundles are temporary active specifications. A successful push absorbs
  delivered intent into baseline documentation. Reopened work MUST reuse the
  same identifier, return it to `suggested`, and append a revision record.
- A semantic active-specification change MUST restart affected CRPs at
  `suggested` and limit renewed review/testing to the documented semantic
  delta. Cohort coordination bundles MAY define shared repository/cohort
  members and verification.
- BCR MUST remain the principal visual review mechanism. `ShowCM` MUST support
  overview plus requested state navigation, including accept/reject and
  repository, cohort, and complete forms.
- Generated artifacts, scratch content, data, logs, and routine test output
  MUST NOT require review. BCR MAY inspect those paths unfiltered on request,
  and tools MAY provide non-blocking advisory findings. Managed lifecycle hooks
  remain in force for governed changes.

### REQ-WINV-013: Cohort Identity, Resolution, and Gate Contract (CRP-259)

- Every lifecycle, membership, review, or completion request MUST resolve one
  explicit **Item** target: an individual CRP/BUG or a declared COH. `CRP` and
  `COH` are different target kinds. Resolution MUST NOT fall back to a row,
  repository, prior selection, or merely active cohort when a selector is
  required.
- A cohort identity MUST be `COH-<prime>`, where `<prime>` identifies its
  single head CRP/BUG. A cohort is invalid unless that head exists, belongs to
  the cohort, and is its only head. Additional members are optional.
- There MUST be no more than one active/open cohort. Inactive/closed cohorts
  are retained as closed evidence. Creating an inactive cohort while an active
  cohort exists is permitted. Opening an inactive cohort MUST atomically close
  the existing active cohort before opening the selected one and MUST refuse if
  it would leave two active cohorts.
  A cohort created while another is open is `paused`; when the open cohort is completed, closed or held, the oldest paused cohort opens by itself (BUG-471). `held` is the operator's own decision and is never opened automatically.

  ⚠ **REVIEW** Current behaviour, under review (BUG-471): reopening is refused while a cohort is open, it does not close that one.
- Adding a member without a cohort selector is permitted only when exactly one
  active cohort exists; it targets that cohort. All membership and lifecycle
  changes MUST validate the complete prospective cohort before persistence and
  MUST roll back as a unit on validation or persistence failure.
- Before AR continuation, a COH operation MUST automatically synchronize
  every declared member to the required gate state. Synchronization is
  fail-closed: an unmet precondition, invalid evidence, unresolved target, or
  member error stops the operation, starts no BCR, and advances no member.
  Gate-state equivalence is satisfied only by the same required lifecycle gate
  with valid evidence; a similarly named or later-looking state is not a
  substitute.
- Once alignment succeeds, the system MUST launch and record exactly one BCR
  for the resolved cohort scope. Its disposition MUST enumerate and resolve
  every member. Individual CRP BCRs remain individual scopes and MUST NOT be
  represented as cohort acceptance.
- CDR is the CRP planning/activation halt. AR is the aligned visual BCR
  decision. `DOIT` is a flow switch that may cross CDR execution pauses but
  MUST stop at AR-BC; it is never an AR bypass. Lifecycle actions,
  including open/close, synchronization, BCR disposition, completion, and
  their audit records, MUST be atomic.
- The Control Hub MUST expose deterministic row actions appropriate to the
  row's Item kind and state, disable or refuse invalid actions, and show the
  resolved target, member dispositions, synchronization/no-op result, BCR
  result, and failure reason in both result UI and append-only audit evidence.

### REQ-WINV-014: Proposal Bundle Document Roles (operator 2026-11-18 00:00:00)

- Each bundle document MUST have its own content and MUST NOT repeat the text
  of another bundle document:
  - `Specification.md`: what and why (intent, Gate 0 Contract).
  - `Implementation_Plan.md`: the concrete planned changes per file and
    function, only where they go beyond the Specification; otherwise a one-line
    "not written yet" or "nothing beyond the Specification" note.
  - `Walkthrough.md`: the path actually taken (deviations, decisions made
    without the operator, issues on the way) and the test evidence.
- Open items MUST be specified (Specification target state or Implementation
  Plan step), never left in the Walkthrough (operator 2026-11-18 00:00:00).
- Operator live tests are guided step by step in the chat; they are not part of
  the bundle documents. The Walkthrough records their results (date, check,
  result).
- Design material (analysis, design decisions, rationale) does not belong in
  the Specification; it goes to the end of the Implementation Plan ("Design
  considerations") for later absorption into the Implementation "Rationale".
- Bundle folders are named `<nnn>_<Kind>-<Slug>` (e.g. `333_CRP-Slug`; CRP-359 revision 3),
  so they sort by number; displays show items as `<nnn>_<Kind>` (e.g. `365_BUG`).
- File names carry the item ID (CRP-359): `Specification <ID>.md`,
  `Implementation Plan <ID>.md`, `Walkthrough <ID>.md`; bundles closed before
  CRP-359 keep the names above.
- The Executive Summary of `Specification.md` MUST state briefly whether, and
  why, the Implementation Plan or the Walkthrough needs review. Without such a
  statement the operator reviews only the Specification.
- Rule candidate: RULE-LCM-009 (learned advice, accepted 2026-11-18 00:00:00).

### REQ-WINV-015: BCR Baseline Choice, Pin and Side-by-Side Mounts (`RULE-REV-012`, CRP-397)

- A baseline MUST be identified solely by its content: the timestamp of the last entry of
  `LCM_Inventory/logs/cm_activity.log` inside the image, read from the mounted drive at mount time and whenever it is
  needed. Mounts and unmounts also happen outside LCM; a baseline mounted outside LCM is recognised by this identity
  and overrides anything LCM remembered about that drive.
- The review baseline MUST be the one the operator chose and MUST stay as chosen: a pin set with `bcr -Drive <X:>`
  (a mounted baseline) or `bcr -Image <file|yyyy-MM-dd>` holds the identity for every BCR, GoodMorning and mount step
  until `bcr -UseDrive <X:>`, on whichever drive that baseline is mounted. When the pinned baseline is no longer mounted
  (restart, unmount), BCR MUST mount its image again if the image is known, otherwise clear the pin and tell the
  operator.
- Without a pin the baseline MUST be the newest completed image found on disk (by backup date); when it is not from
  the current day the operator MUST be told its date and file name (no silent use of an older image).
- Several baselines MAY be mounted at once on the candidate drives F: .. I:. A new image MUST go to a free candidate
  drive; tools MUST NOT dismount or remount a baseline (only the operator dismounts, `RULE-REV-013`), except that
  `bcr -UseDrive <X:>`, the operator's instruction, unmounts an older baseline on that drive (CRP-461). When no
  candidate drive is free, BCR MUST stop and list the mounted baselines. The only drive check is that its volume
  label equals that of D:.
- What LCM knows (pin, the baselines mounted now with their image file when known) MUST be kept in one file at the
  root of LCM_Inventory that states the current situation only and never grows into a log.
- BCR MAY run at any time, with or without an item (a bare number is accepted); the item only names the review window.

```mermaid
flowchart TD
    A(["bcr / GoodMorning / Start-MacriumDailyBackup -Mount"]) --> L["Read every baseline drive F: .. I:<br/>(label of D:): identity = last cm_activity.log entry<br/>(also baselines mounted outside LCM)"]
    L --> U{"bcr -UseDrive X:?"}
    U -- "yes" --> U1["Clear the pin; newest backup file on X:"] --> C
    U -- "no" --> C{"bcr -Drive X: ?"}
    C -- "yes" --> C1{"Baseline with identity on X:?"}
    C1 -- "no" --> S1["Stop: list the mounted baselines"]
    C1 -- "yes" --> C2["Pin its identity"] --> W
    C -- "no" --> D{"bcr -Image file or date?"}
    D -- "yes" --> E
    D -- "no" --> P{"Pin set?"}
    P -- "yes" --> P1{"Pinned identity mounted<br/>on some drive?"}
    P1 -- "yes" --> W
    P1 -- "no" --> P2{"Its image known?"}
    P2 -- "yes" --> F
    P2 -- "no" --> P3["Clear the pin; tell the operator"] --> N
    P -- "no" --> N["Newest completed image on disk"]
    N --> N1{"From today?"}
    N1 -- "no" --> N2["Tell the operator date and file"] --> E
    N1 -- "yes" --> E{"Image's identity known<br/>and mounted?"}
    E -- "yes" --> W
    E -- "no" --> F{"Free drive among F: .. I:?"}
    F -- "no" --> S2["Stop: list the mounted baselines;<br/>the operator dismounts one"]
    F -- "yes" --> M["Mount on the free drive; keep every other baseline;<br/>read its identity; remember image -> identity"] --> W
    W["Baseline in use (pinned when chosen with -Drive or -Image)<br/>file states the current situation"] --> R["Open or refresh the own _LCM review window"]
```
### REQ-WINV-016: DO Gateway Route: Local Or Daemon (CRP-361)

Moved to [App 2, DO Gateway](App%232-DOGateway/Requirements.md) (CRP-506); the identifier stays.

### REQ-WINV-019: Tool Catalog And Elevation (CRP-422 Part 1)

Normative statements the current code implements (Implementation 3.19, Architecture 7). A statement marked "under
review (CRP-<nnn>)" is current behaviour whose correction is planned there; it is not a target.

```mermaid
flowchart LR
    OP(["Operator"]) --> U1["start a tool<br/>by short name"]
    OP --> U2["change catalog values<br/>Tool Explorer, Set"]
    OP --> U3["review admin values<br/>and permitted actions"]
    AI(["AI host"]) --> U4["run a tool<br/>through DO"]
    U1 --> DO["DO daemon decides<br/>elevation"]
    U4 --> DO
    U2 --> CAT["catalog build<br/>tools.db, trampolines, policy"]
    U3 --> CAT
    CAT --> DO
```

Catalog:
- Every tool file in the scan locations MUST have exactly one `tools` row and one trampoline per short name and alias
  (AutoHotkey atoms none); the catalog build MUST write `tools.db`, the trampolines and the elevation policy in the same
  run, and a failed policy export MUST fail the build (BUG-429).
- The catalog values come from the stored row, a dictionary in the build script and
  `config/tool_catalog_overrides.json`, a later source winning (under review: CRP-428). The build MUST keep a stored
  `tools.admin`; a new tool MUST start as no (CRP-427).
- A Tool Explorer edit MUST be stored in `config/tool_catalog_overrides.json` and applied by the catalog build before the
  page reports success; the page MUST NOT report success without a confirmed store write and MUST NOT show a value held
  in the browser as a catalog value (BUG-429). A Tool Explorer action the DO daemon does not implement MUST answer an
  error, never a success (BUG-429; decision per action: CRP-428).

Elevation (CRP-427, RULE-ELEV-001):
- `tools.admin` MUST be yes (1) or no (0). Yes means eligible for elevation and MUST NOT elevate by itself.
- Every eligible tool MUST have a list of the elevated actions it may call.
- The DO daemon MUST run a command elevated only when the request is authenticated, the user is an administrator, the
  calling tool (else the action itself) is eligible and every named elevated action is in its list; a composite command
  MUST run non-elevated.
- A trampoline of an eligible tool that lists its own action MUST ask the DO daemon for elevation when started
  non-elevated, naming the tool script, never itself (BUG-421).
- Daemon pages MUST carry the daemon key only for same-origin requests; after a daemon restart a page MUST renew its key
  and repeat a refused request at most once; a foreign origin MUST NOT obtain the key (BUG-433).

### REQ-WINV-020: Publish Criterion (CRP-439, operator 2026-12-22 00:00:00)

- PUBLISH MUST push every governed repository (LCM core or classified governed) with commits not on its remote when it
  passes the general readiness check; there is no held repository.
- A governed repository that fails readiness at a gate with a known deterministic repair (rules link, UTF-8 BOM) MUST be
  repaired, re-checked and committed as a checkpoint before its push, when it has no other pending change; any other
  failure MUST skip the repository and report the failing gate with the proposed step.
- A repository that is not governed MUST NOT be pushed; PUBLISH MUST list it with the steps that bring it into the
  governed state.
- A missing remote MUST be created first (private), then pushed (BUG-437); an item MUST stay completed while one of its
  repositories holds commits on no remote (BUG-438).

### REQ-WINV-017: Completion Gates (CRP-386, BUG-393, BUG-403)

- Before `COMPLETE` commits anything, it MUST refuse (no change made; only an incomplete live review continues under `-Force` with a warning) when:
  - a forward transition of an item is not ready: documents, documentation or rule checks (BUG-467);
  - an item with a live-test script has an incomplete operator live review (CRP-386);
  - an item's bundle names an open item that is not passed on to a live item or marked DONE / DROPPED (BUG-393);
    the lifecycle also refuses `verified` for such an item;
  - a repository's functional code changed without a change of its main documentation beyond header stamps, and no
    bundle of the items states `Documentation impact: none (<reason>)` (BUG-403, RULE-DOC-011 (5)).

### REQ-WINV-021: Lifecycle Actions And Readiness (CRP-266, BUG-467)

- Eligibility of a lifecycle, cohort, FIX, priority or workspace switch action MUST come from one status module; a
  request MUST carry the state revision it rests on, and a refused or outdated request MUST change nothing.
- The Control Hub MUST send typed requests for these actions and assemble no command string. Current behaviour, under
  review: maintenance, review temp purge, the BCR cohort preview, push and the legacy bulk commit, delete and defer are
  still command strings.
- Every forward transition MUST require the rule checks and the documentation check, and from `verified` on the
  written bundle documents.

### REQ-WINV-018: Live Display Data Service (CRP-382)

- The data service `tools/lcm_data_service.py` MUST run non-elevated, listen on the loopback interface only
  (`127.0.0.1:9877`, override `LCM_DATA_SERVICE_PORT`) and answer only requests carrying the DO daemon's per-boot key
  (`X-LCM-Key`); requests with browser markers (`Origin`, `Sec-Fetch-*`) MUST be refused (HTTP 403).
- It MUST serve registered read-only views only (no SQL from the network) and MUST NOT write any database.
- The DO daemon MUST start, check and stop it; display pages MUST read their data through the daemon (`/data/<view>`),
  never from the service directly.
