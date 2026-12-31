# Architecture Specification: Workspace Inventory & Configuration Management Control Hub

Module: docs/Architecture.md  
Purpose: Authoritative architectural specification for LCM_Inventory, the central Configuration Management (CM), proposal ledger, and review-gating engine of the Lifecycle Model (LCM).  
Path: LCM_Inventory/docs/Architecture.md  
Authors: Rolf, LCM_AI Engine, Claude  
Version: 11.0.0
Status: Authoritative Architecture  
Date: 2026-12-29 18:45:17

---

## 1.1 Control Hub Daemon And Live Display Data (two loopback listeners)

The displays and the CM Control Hub use two listeners on the loopback interface:

| Listener | Process | Token | Role |
|:---|:---|:---|:---|
| `127.0.0.1:9876` | DO daemon `LCM_Inventory/DoT/do.exe daemon` (Go, `src/do/`) | elevated (logon task, RunLevel Highest) | serves the display pages, runs commands (`/execute`: elevated only for an elevated atom of an admin tool, CRP-343; everything else with the operator's explorer token), forwards data requests (`/data/<view>`) |
| `127.0.0.1:9877` | data service `LCM_Inventory/tools/lcm_data_service.py` | non-elevated (started by the daemon with the explorer token) | answers registered read-only views of `proposals.db` and `tools.db` and the proposal document files, only to the daemon |

Why a second port (CRP-382 decision C, operator 2026-11-20 00:00:00): the Go daemon has no SQLite driver; a driver in the daemon
would be its first external dependency (option A). A Python query helper started per request (option B) costs about
75 ms of process start per call while the query itself takes about 4 ms (measured on `tools.db`), and the open pages
check their data every 2.5 s. The resident Python service (option C) keeps only the query cost, uses the SQLite support
built into Python, and reads the databases without the daemon's elevated token. It answers only the daemon: every
request needs the daemon's per-boot key (`X-LCM-Key`), and requests from a web page are refused, so pages read their
data same-origin through the daemon (`Implementation of Security in LCM.md`, section 2.3).

Availability: the registered `LCM_DesktopDaemon_<user>` logon task is the single automatic startup owner. It starts
`DoT\do.exe daemon -port 9876` at interactive logon and uses bounded Task Scheduler restart-on-failure recovery; the legacy HKCU Run launcher and a
repeating watchdog are intentionally absent. A trusted launcher may start the task only after the operator explicitly
requests it (for example `Show-LcmControl.ps1 -StartDaemon`); browser JavaScript never starts it. The daemon starts the
data service, checks it every 15 s, starts it again when it does not answer (at most every 30 s) and stops it with
itself; the service ends by itself when the daemon stops answering or its own code changes.

Live data: the Control Hub, Dates, Tool Explorer, Tool Intents, Atoms, Home, Strategy, Live Review and Supervision
displays hold no data of their own. Each page is a template that loads its rows through the daemon from the data
service, checks the data revision every 2.5 s and applies a new one in place; its header shows the time and source of
the data. A data change needs no render; only a template change renders the page again. After a lifecycle change
`ProposalManager.psm1` still calls the daemon's `POST /hub-refresh` (CRP-320), which only acknowledges: the open
pages take the change from the data revision. Displays whose data lives in files (rules, workspace inventory,
readiness, failure analysis, HaSSD06 inventory) render their data into the page.

```mermaid
flowchart LR
    Page["Display pages<br/>hub, dates, tools, tool_intents, atoms,<br/>home, strategies, live_review, supervision"] -- "GET /displays/data/<id>, /data/<view>" --> Daemon["DO daemon :9876<br/>do.exe (elevated)"]
    Daemon -- "X-LCM-Key, read-only views" --> Service["lcm_data_service.py :9877<br/>(non-elevated)"]
    Service --> P[(proposals.db)]
    Service --> T[(tools.db)]
    Service --> F["documents, activity log, receipts"]
```

---

## 1.2 Original Proposal Intake Records

Each proposal bundle retains its operator-authored intake in
`Original_Proposal.md`. This record is distinct from `Specification.md`,
`Implementation_Plan.md`, and `Walkthrough.md`: it preserves the original
proposal wording, while those lifecycle documents capture subsequently approved
requirements, implementation, and verification. Status (BUG-403, 2026-12-12 00:00:00): ShowCM's **Edit Original CRP** action
was removed by CRP-354 revision 2; `Original_Proposal.md` remains only in a few legacy bundles (read-only history).
Since CRP-354 the single document action is **Show CRP**: it opens the bundle's Specification, Implementation Plan
and Walkthrough as Notepad++ tabs through a direct DO call (the former Show Specification / Plan / Walkthrough /
Diff actions are removed; the rendered preview stays). Control Hub actions that run tools wait synchronously for the
DO daemon (up to 590 s) before the display refreshes (BUG-380 B13).

The three lifecycle documents divide the work: the Specification says what and
why, the Implementation Plan lists the concrete changes, and the Walkthrough
records the path actually taken and the test evidence. The Specification's
Executive Summary tells the reviewer whether the other two need reading
(REQ-WINV-014).

For historical proposals whose original intake was not retained, restoration
must be explicitly identified and limited to the authoritative ledger intake
fields. A reconstructed record is not evidence of wording that was not retained.

---

## 1. System Overview & End-User Perspective

**`LCM_Inventory`** serves as the central operational hub and single source of truth for the entire Lifecycle Model (LCM) multi-repository ecosystem. It governs configuration tracking, change request proposal (CRP) state progression, multi-repository review gating via Beyond Compare 5, drift auditing, and multi-repo remote push orchestration.

From an operator and AI agent perspective, `LCM_Inventory` provides three primary interaction surfaces:
1. **Interactive UI Dashboards**: Fast, single-instance HTML/JS control hubs launched via local loopback web channels (e.g. CM Control Hub, Tool Explorer, Readiness Modal, Table Viewers). `ShowAtoms` shows every atom of the tool store with its elevation, the level of its owning tool, its callers and open consistency conflicts; `ShowToolIntents` shows per intent the tool level and whether its atom runs elevated (CRP-363). A table whose columns do not fit the window scrolls horizontally with the scroll bar in view. `ShowHome` (`http://127.0.0.1:9876/`) is the entry to all standard displays: grouped by subsystem, ordered by significance, with call-up and the display hierarchy; Back on every display leads one level up in that hierarchy (CRP-410).
2. **Deterministic CLI Tooling**: Modular PowerShell 7 automation scripts conforming to Microsoft approved verbs and universal `-h` help banners.
3. **Canonical Data Stores**: SQLite stores `data/proposals/proposals.db` (proposal ledger and lifecycle, committed as the text projection `proposals.sql`) and `data/tools/tools.db` (tool store: catalog, intents, atoms, standard displays), and the audit manifest `data/inventory.json` written by `Invoke-LCM_Audit.ps1`.

```mermaid
graph TB
    subgraph UI_Layer["Presentation & Interaction Layer"]
        CM_HUB["CM Control Hub<br/>Show-LcmControl.ps1"]
        TOOL_EXP["LCM Tool Explorer<br/>Show-ToolsExplorer.ps1"]
        READINESS_UI["Readiness<br/>Show-LCM_Readiness.ps1"]
        BC_GATE["Macrium BCR<br/>Invoke-MacriumBcrReview.ps1"]
    end

    subgraph Runtime_Layer["Loopback Runtime"]
        DO_D["DO daemon :9876<br/>DoT/do.exe (elevated)"]
        DATA_S["Data service :9877<br/>lcm_data_service.py (non-elevated)"]
    end

    subgraph Control_Layer["Governance & Orchestration Engine"]
        PM_MOD["ProposalManager.psm1<br/>Proposal lifecycle"]
        AUDIT_ENG["Invoke-LCM_Audit.ps1<br/>Multi-Repo Audit"]
        PUSH_ENG["Invoke-LCM_Push.ps1<br/>Lockstep Publish"]
        HEALTH_ENG["Test-LCMRuleHealth.ps1<br/>Rule Link Auditor"]
    end

    subgraph Persistence_Layer["Canonical Data Stores"]
        PROP_DB[("proposals.db<br/>Proposal ledger (SQLite)")]
        TOOLS_DB[("tools.db<br/>Tool store (SQLite)")]
        INV_LEDGER[("inventory.json<br/>Workspace Inventory Matrix")]
        REV_RECEIPTS[("data/reviews/<br/>Review Receipts")]
    end

    subgraph Governed_Space["Current Governed LCM Roots"]
        REPO_ROOT["Git_Repositories (Root)"]
        REPO_SUBS["LCM_Supervision"]
        REPO_COMPS["LCM_AI, LCM_Inventory, and LCM_Shared"]
    end

    CM_HUB --> DO_D
    TOOL_EXP --> DO_D
    DO_D --> DATA_S
    DATA_S --> PROP_DB
    DATA_S --> TOOLS_DB
    DATA_S -- "Status Control: Invoke-ProposalAction.ps1" --> PM_MOD
    BC_GATE --> PM_MOD
    READINESS_UI --> REV_RECEIPTS

    PM_MOD <--> PROP_DB
    PM_MOD --> REV_RECEIPTS

    AUDIT_ENG --> INV_LEDGER
    AUDIT_ENG --> Governed_Space
    PUSH_ENG --> PROP_DB
    PUSH_ENG --> Governed_Space
    HEALTH_ENG --> Governed_Space

```

---

## 2. Proposal Lifecycle & Recovery Progression

All modifications to workspace code, documentation, and configuration operate under the flat proposal lifecycle; its
authoritative state table is in `LCM_AI/.agents/rules/ProposalReviewFlowPolicy.md` (CRP-261), and
`ProposalManager.psm1` (`Move-LcmProposalLifecycleState`) applies it to the ledger `proposals.db`:

```mermaid
stateDiagram-v2
    [*] --> suggested: registered (New-LCM_Proposal)
    suggested --> in_progress: do / Proceed (CDR)
    in_progress --> verified: verify (syntax gates, tests, open items, documentation gate)
    verified --> in_review: bcr (AR, Macrium BCR)
    in_review --> completed: COMPLETE (review accepted, local commit)
    completed --> pushed: PUBLISH (Invoke-LCM_Push.ps1)
    pushed --> in_progress: reinstate -Changes
    pushed --> suggested: reinstate
    in_review --> in_progress: reopen
    in_review --> rejected: reject
    suggested --> withdrawn: withdraw
    in_progress --> held: hold
    held --> in_progress: continue
    pushed --> [*]

```

### Proposal State Definitions:
- **`suggested`**: Item registered with title, scope and bundle; nothing changed yet (CDR boundary).
- **`in_progress`**: Implementation running (`do` = DOIT up to AR-BC, never through it).
- **`verified`**: Syntax gates and tests passed, every open item passed on, main documentation updated.
- **`in_review`**: AR visual review (BCR) open for exactly this item or cohort.
- **`completed`**: Review accepted; review receipt in `data/reviews/` and local commit (`Complete-Review.ps1`); never pushed.
- **`pushed`**: Published to the remote repositories by `Invoke-LCM_Push.ps1` (PUBLISH).
- **`held`**, **`withdrawn`**, **`rejected`**, **`superseded`**: exceptional and terminal states; `held` resumes with `continue`.

### 2.1 Recovery Lifecycle Record

The canonical lifecycle record is a flat `state_reason` pair: `state` is the
current lifecycle value and `state_reason` is the operator or system reason for
that current value. The pair replaces competing lifecycle interpretations from
`progress_state` and `disposition`; retained legacy fields are display-only
compatibility data.

Existing `state_history` entries are immutable evidence. New lifecycle events
are appended only and may carry richer transition metadata (previous state,
reason, actor, timestamp, cohort, review/test scope, and linkage). They do not
rewrite historical records to fit the newer shape.

CRP bundles are temporary active-work specifications, not permanent duplicate
history. On a successful push, their delivered content is absorbed into the
repository baseline documentation and retained ledger/history evidence. If
further work is required, the same identifier reopens in `suggested` with a
new forward-only revision record rather than creating a replacement CRP solely
to revise the prior work.

### 2.2 Cohorts, Specifications, and Review Surfaces

A cohort coordination bundle may group repository and/or cohort work, exact
members, dependencies, semantic specification deltas, and shared verification.
It does not replace member history or permit ambiguous scope.

Baseline tripartite documentation defines durable behavior; an active CRP/BUG
specification defines the temporary delta. A semantic change to an active
specification restarts each affected CRP at `suggested`, records the delta, and
requires delta-only review and testing for the changed semantics. Unaffected
validated evidence remains intact.

Beyond Compare Review (BCR) is the primary visual review surface. `ShowCM` is
both the overview and the requested state-navigation surface: it must expose
state-appropriate accept/reject actions and repository, cohort, and complete
forms without inferring an ambiguous CRP-only scope.

### 2.3 Cohort Coordination Model (CRP-259 Baseline Absorption)

The Control Hub coordinates two different targets. A **CRP** is an individual
proposal or BUG work item; a **COH** is a declared coordination cohort. An
operator action always resolves to one explicit **Item** target: either a
CRP/BUG or a COH. A repository name, a visible row, an active cohort, or a
previous selection is not an implicit substitute for that target.

A COH has the identity `COH-<prime>`. Its prime is the identity of its single
head CRP/BUG, so a COH is valid only while that head is a valid member and is
the sole head. Additional members are optional. A cohort is either active/open
or inactive/closed. At most one active/open COH may exist at a time; closed
cohorts remain historical, immutable coordination evidence and are never
silently reactivated.

A cohort created while another is open is `paused`; when the open cohort is completed, closed or held, the oldest paused cohort opens by itself (BUG-471). `held` is the operator's own decision and is never opened automatically.

⚠ **REVIEW** Current behaviour, under review (BUG-471): reopening is refused while a cohort is open, it does not close that one.

An inactive COH may be created while another COH is active. Opening it first
closes the currently active cohort, then opens the selected inactive cohort as
one lifecycle operation; opening cannot produce a second active cohort. When
exactly one active COH exists, an otherwise unqualified add-member action adds
to that COH. Every other cohort action requires a resolved explicit target.
Membership validation is atomic: duplicate members, absent members, a changed
or missing head, invalid state, or a conflicting active COH rejects the entire
operation without partial membership or lifecycle changes.

The hub must make this scope visible in its result/audit surfaces: the resolved
Item target, COH identity and head, member dispositions, synchronization
result, exact BCR scope, and any refusal reason are displayed and recorded.
This baseline absorbs the durable cohort decisions from CRP-259; its proposal
bundle remains the historical delivery record rather than a competing
methodology source.

---

## 3. Macrium BCR Review Gate Architecture

Per `RULE-REV-001` - `008` ([`ReviewCommitGovernancePolicy.md`](../../LCM_AI/.agents/rules/ReviewCommitGovernancePolicy.md)), direct un-reviewed commits are prohibited. The review gating pipeline isolates changes, performs side-by-side verification, and audits all approvals:

```mermaid
sequenceDiagram
    autonumber
    actor Operator as Operator
    participant Agent as AI host
    participant BCR as Invoke-MacriumBcrReview.ps1
    participant BC5 as Beyond Compare 5 _LCM profile
    participant Done as Complete-Review.ps1
    participant Git as Git repositories

    Agent->>BCR: bcr <item>
    BCR->>BCR: Prepare or reuse the Macrium baseline
    BCR->>BC5: Open baseline against the live roots
    Operator->>BC5: Inspect the differences
    Operator->>Agent: accept
    Agent->>Done: Complete-Review <items>
    Done->>Done: Readiness, documentation and lifecycle checks
    Done->>Git: One commit per changed repository (disk state), receipt in data/reviews
    Done-->>Agent: Commits and receipts
```

The review window changes nothing; the commit is made only at completion, after the operator's acceptance.

---

## 4. Multi-Repository Governance & Link Topology

Status (BUG-407, 2026-12-14 00:00:00): the canonical physical storage of all 21 authoritative governance policies is `LCM_AI/.agents/rules/`. The workspace root and every other repository link their `.agents` folder to `LCM_AI/.agents` via a single-hop directory symlink with a relative target (`..\LCM_AI\.agents`; formerly NTFS junctions with absolute targets). A mounted Macrium baseline therefore resolves every link inside the image, so BCR compares the baseline rules against the live rules:

```mermaid
graph TD
    classDef hub fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#fff;
    classDef spk fill:#0f172a,stroke:#94a3b8,stroke-width:1px,color:#fff;

    HUB["Canonical Governance Rules Hub<br/>LCM_AI/.agents/rules/<br/>(21 Authoritative Policies)"]:::hub

    ROOT["Git_Repositories/.agents"]:::spk
    WAI["LCM_Inventory/.agents"]:::spk
    WSUP["LCM_Supervision/.agents"]:::spk
    HASS["HaSSD06_Inventory/.agents"]:::spk
    OTHER["All Other Governed Repos/.agents"]:::spk

    HUB ==>|relative symlink| ROOT
    HUB ==>|relative symlink| WAI
    HUB ==>|relative symlink| WSUP
    HUB ==>|relative symlink| HASS
    HUB ==>|relative symlink| OTHER

```

This topology ensures 100% rule discovery whether opening the root workspace container or any isolated child repository folder in IDE sessions.

<!-- FixDocumentation: CRP-196 Architecture -->
## 5. Proposed Documentation Reconciliation Service

`LCM_Inventory` hosts `Fix-Documentation.ps1` as the evidence-bound
documentation reconciliation service. It receives explicit CRP/BUG scopes,
resolves repository-qualified tripartite payloads, records manifests and
receipts, and dispatches per-repository BCompare review without changing
implementation or lifecycle state.
<!-- /FixDocumentation -->

## 6. ADMINMODE Rule-Change Authorization

Rule changes are privileged governance mutations, not ordinary documentation
edits. `ADMINMODE` gates them independently of process elevation:

1. The workspace initializes hidden ADMINMODE state when it opens.
2. The current user is eligible only when their Windows identity belongs to the
   local Administrators group (SID `S-1-5-32-544`).
3. An eligible user starts with ADMINMODE enabled and may use
   `Make-Admin -Mode On|Off`; a non-admin request leaves the state unchanged
   without interactive output.
4. Before review submission commits staged authority-rule paths, the
   governance engine verifies ADMINMODE for the same user SID.
5. Every initialization, enable/disable request, denial, and CRP rule-change
   authorization writes the current user, SID, CRP identifier, and affected
   rule paths to `logs/cm_activity.log`.

ADMINMODE is deliberately absent from standard dashboards and is not an
elevation signal. A non-elevated administrator may be authorized for rule
changes, while an elevated process without eligible Windows group membership is
not.

## 7. Tool Catalog And Elevation (CRP-422 Part 1)

Every tool the operator or an AI starts by name is a row of the tool catalog (`data/tools/tools.db`, data design
`DataDesign-Tools.md`); its short name is a trampoline in `DoT/`. Whether a tool may run elevated is decided in two
places: the catalog build keeps every tool's admin value (eligible or not) and generates its trampoline, and the DO daemon decides
each request from the elevation policy exported from the catalog. Details of every step: Implementation 3.19. The
three charts below show the current behaviour; places marked "under review" are planned in the named item.

### 7.1 Catalog Build

Where the catalog values come from and where they go. A later source wins over an earlier one; a Tool Explorer edit
therefore goes into the overrides file, the last source a person writes (BUG-429).

```mermaid
flowchart LR
    FILES["tool files in the<br/>scan locations"] --> BUILD
    ROW["1 stored row<br/>tools.db"] --> MERGE
    DICT["2 dictionary in<br/>Update-ToolCatalog.ps1"] --> MERGE
    OVR["3 overrides file<br/>tool_catalog_overrides.json"] --> MERGE
    TE["Tool Explorer<br/>Set"] -- "POST /sync_json" --> OVR
    MERGE["metadata merge<br/>later source wins"] --> BUILD["catalog build<br/>Update-ToolCatalog.ps1"]
    BUILD --> DB[("tools.db<br/>tools, intents, atoms")]
    BUILD --> DOT["DoT/*.cmd<br/>trampolines"]
    BUILD --> POL["elevation_policy.json<br/>(export at the end)"]
    DB --> READ["Tool Explorer<br/>ShowToolIntents, ShowAtoms"]
    POL --> DO["DO daemon"]
```

Under review: the metadata sources of the other columns (CRP-428) and the per-browser staging of Tool Explorer edits
(CRP-428).

### 7.2 Trampoline Launch

What happens when a short name is typed in a console. Only eligible tools that list their own action have the
elevation branch.

```mermaid
flowchart LR
    OP["operator types<br/>a short name"] --> LVL{"admin yes and<br/>own action listed?"}
    LVL -- "no" --> RUN["tool runs with<br/>the console's rights"]
    LVL -- "yes" --> NS{"console already<br/>elevated?"}
    NS -- "yes" --> RUN
    NS -- "no" --> DOE["do.cmd -elevated -noexit<br/>names the tool script"]
    DOE --> DEC{"DO decision<br/>(7.3)"}
    DEC -- "granted" --> ELC["elevated console<br/>stays open"]
    DEC -- "refused" --> REF["REFUSED, exit 1<br/>nothing runs"]
```

### 7.3 DO Elevation Decision

How the DO daemon decides a request (`/execute`, `/api/action`). The policy names the elevated actions, the admin
value of every tool and its list. One decision serves every request (CRP-427).

```mermaid
flowchart LR
    REQ["request<br/>command, -elevated?"] --> ATM{"elevated action,<br/>single command,<br/>authenticated?"}
    ATM -- "no" --> NEL["non-elevated"]
    ATM -- "yes" --> ADM{"user is an<br/>administrator?"}
    ADM -- "no" --> NEL
    ADM -- "yes" --> WHO["tool = catalogued caller,<br/>else the action itself"]
    WHO --> LST{"tool eligible and<br/>action in its list?"}
    LST -- "no" --> NEL
    LST -- "yes" --> ELV["elevated"]
    NEL --> ASK{"-elevated<br/>asked?"}
    ASK -- "yes" --> RFS["REFUSED, exit 1"]
    ASK -- "no" --> RUNU["runs with the<br/>explorer token"]
    ELV --> RUNE["runs with the<br/>daemon token"]
```

---

## 8. Working in a sandbox

A sandbox is a mounted Macrium image (or a saved copy of one) prepared by `tools/lcm_sandbox.py init` (CRP-253, CRP-477). Work done there reaches live only through `transfer` and `pull`. Its mechanics: `Implementation.md`, "Sandbox tool".

**Start:** run `sandbox.cmd` in the sandbox root; it opens `Sandbox.code-workspace` there, shown as "Sandbox (Workspace)" on a light pink background. The sandbox IDE has its own profile and trust list; VS Code should open it trusted (not tried yet; sandboxes made before 2026-12-29 00:00:00 ask, and the answer is stored in the list the live VS Code uses too). Claude Code asks separately: check that the path is on the sandbox drive.

**One awake sandbox:** several may be mounted, but only one runs a DO daemon. `lcmsandbox awake <drive:>` wakes one and puts the others to sleep, `lcmsandbox sleep <drive:>` stops it; a sandbox GoodMorning wakes its own. The daemon is not elevated.

**Protection is partial:** Git remotes are removed and the publishing and registering tools are stubbed, so nothing is pushed or published from a sandbox. A guard against the live drive `D:` checks the tool calls of Claude Code and, as a VS Code agent hook, of Copilot (the Copilot one is not tried yet); other programs can reach `D:`. System tools are used from `D:\Tools`, which the sandbox AI may name (and therefore could write to). The cloud drive is blocked.

| Do not | Why |
|:---|:---|
| Use Copilot with Autopilot or "Allow all" | Its `D:` guard is not tried yet |
| Run `bcr` | It does not work there yet and may change the live Beyond Compare profile; review the work on live after `pull` |
| Turn Settings Sync on | Sandbox settings would reach the live VS Code |
| Work in a sandbox window opened by the live VS Code instance | It has the live environment; use `sandbox.cmd` |
| Reboot with a sandbox on a mounted image | The mount is lost; hibernate, or save the sandbox first |
| Dismount before `transfer` | The work exists only on the mounted drive |
| Keep the copied VS Code profile anywhere else | `LCM_Inventory/scratch/vscode-data` holds sign-ins |

**Sandboxes made before CRP-477** (first one: 2026-12-28 00:00:00): a GoodMorning tries to start the live DO daemon task, and `transfer` would copy the sign-ins of the VS Code profile. Do not run either there.

**State 2026-12-29:** the CRP-477 changes have not run on a real image; `transfer`, `pull` and `relocate` have not run on a real drive.

## App Index

| App | Title | Documents |
|:---|:---|:---|
| App: 1 | Standard Displays | not yet split; its contract is a separate item |
| App: 2 | DO Gateway | [Architecture](App%232-DOGateway/Architecture.md) · [Requirements](App%232-DOGateway/Requirements.md) · [Implementation](App%232-DOGateway/Implementation.md) |
| App: 3 | Review Tables | [Architecture](App%233-ReviewTables/Architecture.md) · [Requirements](App%233-ReviewTables/Requirements.md) · [Implementation](App%233-ReviewTables/Implementation.md) |
