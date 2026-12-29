# LCM Proposals Database Design Specification

Module: docs/DataDesign-Proposals.md  
Purpose: Authoritative data architecture, SQLite schema, constraints, views, and dual-state projection invariants for the LCM Proposals ledger.  
Path: LCM_Inventory/docs/DataDesign-Proposals.md  
Authors: Rolf, LCM_AI Governance, Claude  
Version: 10.8.11  
Status: Authoritative Data Specification  
Date: 2026-12-26 14:00:15

---

## 1. Executive Summary & Purpose

The **LCM Proposals Database** (`proposals.db`) serves as the high-speed relational store for all Change Request Proposals (CRPs), bug fixes (`BUG-nnn`), and review cohorts within the Lifecycle Model (LCM) architecture. Governed by `CRP-322`, this store implements the **Dual-State Projection Architecture**:
- **Binary Runtime Engine (`data/proposals/proposals.db`)**: High-performance local SQLite database (git-ignored per `RULE-REV-001`) enabling sub-millisecond query execution, indexed lookups, and version partitioning in `ShowCM`.
- **Textual Baseline (`data/proposals/proposals.sql`)**: deterministic SQL projection written at push (`proposals.json` retired by CRP-358 on 2026-12-01 00:00:00; formerly also a committed JSON ledger) for transparent diffs, code reviews in Beyond Compare, and auditable history.
- **Ledger item texts (`docs/Proposals/_blobs/`, CRP-358 2026-12-01 00:00:00)**: prose columns of the ledger as files; internal representations of table columns, exempt from review, committed by the push together with the `.sql` projection and checked against the rows (`tools/lcm_db_store.py --action check`).

---

## 2. Table Schemas & Constraints

### 2.1 Table: `proposals`
Stores all lifecycle attributes, metadata, dates, and state transitions for each proposal.

Columns of the live table (78; check constraints as in the DDL of `tools/sync_proposals_db.py` and
`tools/lcm_proposal_store.py`, which are authoritative). Lists, dates, history and prose live in the child tables of
section 2.4:

```text
    id INTEGER PRIMARY KEY,
    crp_id TEXT NOT NULL,
    lcm_version TEXT NOT NULL,
    state TEXT NOT NULL,
    progress_state TEXT,
    priority INTEGER,
    origin_repo TEXT,
    title TEXT NOT NULL,
    details TEXT,
    author TEXT,
    created_at TEXT,
    pushed_at TEXT,
    bundle_dir TEXT,
    disposition TEXT,
    flow_mode TEXT,
    is_active INTEGER,
    is_historical INTEGER,
    raw_json TEXT NOT NULL,
    bundle_id TEXT,
    cr_id TEXT,
    plan_path TEXT,
    walkthrough_path TEXT,
    commit_sha TEXT,
    github_url TEXT,
    app_id TEXT,
    primary_app TEXT,
    archive_run TEXT,
    bcr_disposition TEXT,
    bcr_scope TEXT,
    type TEXT,
    tier TEXT,
    test_scope TEXT,
    resume_state TEXT,
    bug_id TEXT,
    bundle_path TEXT,
    specification_path TEXT,
    plan_state TEXT,
    supersedes TEXT,
    superseded_by TEXT,
    severity TEXT,
    successor_crp TEXT,
    original_crp_id TEXT,
    review_receipt TEXT,
    cohort_gate_last_outcome TEXT,
    cohort_gate_last_gate TEXT,
    bcr_resolution_receipt TEXT,
    bcr_review_receipt TEXT,
    bcr_bypass_authorized_by TEXT,
    description TEXT,
    hold_reason TEXT,
    completed_at TEXT,
    archived_at TEXT,
    bcr_disposition_at TEXT,
    bcr_initiated_at TEXT,
    superseded_at TEXT,
    supersedes_at TEXT,
    gate1_accepted_at TEXT,
    bcr_bypass_authorized_at TEXT,
    bug_reclassified_at TEXT,
    origin_major INTEGER,
    superseded_by_id INTEGER,
    supersedes_id INTEGER,
    reinstatement_revision INTEGER,
    max_regression_depth INTEGER,
    always_proceed INTEGER,
    regression_needed INTEGER,
    gate1_accepted INTEGER,
    minimal_tests INTEGER,
    bcr_bypass_authorized INTEGER,
    immediate_recovery_started_at TEXT,
    immediate_recovery_ended_at TEXT,
    retired_at TEXT,
    final_result TEXT,
    status_note TEXT,
    parent_crp_id INTEGER,
    regression_depth INTEGER,
    negative_priority INTEGER,
    quality_checks_deferred INTEGER
```

#### Constraints & Data Integrity:
- **`id` (PRIMARY KEY)**: Strict sequential integer proposal identifier (`RULE-LCM-012`).
- **`crp_id` (UNIQUE)**: Canonical string identifier (`CRP-nnn` or `BUG-nnn`).
- **`state`**: a lifecycle state of `ProposalReviewFlowPolicy.md` (`RULE-LCM-007`), enforced by the lifecycle module.
- **`lcm_version` (NOT NULL)**: Version tag (e.g. `10.2.3`) enabling partitioning between active series and historical baselines.
- **`gate1_accepted` (BOOLEAN CHECK)**: Binary flag (0 or 1) enforcing authoritative CDR specification acceptance.

---

### 2.2 Table: `review_cohorts`
Maintains atomic multi-proposal and cross-repository synchronization groups (`RULE-LCM-009`).

```sql
CREATE TABLE "review_cohorts" (
    cohort_id         TEXT PRIMARY KEY,
    prime_proposal_id INTEGER NOT NULL REFERENCES proposals(id),
    state             TEXT NOT NULL CHECK (state IN ('open', 'paused', 'held', 'closed')),
    created_at        TEXT NOT NULL,
    updated_at        TEXT NOT NULL,
    closed_at         TEXT
);
CREATE UNIQUE INDEX idx_one_open_cohort ON review_cohorts(state) WHERE state = 'open';
```

At most one cohort is `open`. A cohort created while another is open is `paused` and opens by itself when the open
one is completed, closed or held (BUG-471); `held` is the operator's decision. Members, repositories, gate history
and audit are child tables (section 2.4).

---

### 2.3 Tables: `strategies`, `strategy_crps` (CRP-358 strategies step, 2026-11-20 00:00:00)

```sql
CREATE TABLE IF NOT EXISTS strategies (strategy_id TEXT PRIMARY KEY, title TEXT, description TEXT, state TEXT,
    created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS strategy_crps (strategy_id TEXT, crp_id TEXT, goal_role TEXT);
```

- The tables are the only strategy store; `data/proposals/strategies.json` is retired and deleted.
- The strategies tables are part of the publish projection `proposals.sql` (written at push); after a pull the git hooks `post-checkout` / `post-merge` compare the store with the projection
  (`lcm_db_store.py --action after-git`, BUG-460: nothing is rebuilt unasked). `strategies.sql` is retired (CRP-358 proposals step, 2026-12-01 00:00:00).
- Readers: `Show-Strategies.ps1` (`--action export-strategies`, read-only), `Test-LcmStrategyConsistency.ps1` (`--action check-strategies`).

### 2.4 Ledger Without Blobs (CRP-358 proposals step; the only ledger since 2026-12-01 00:00:00, proposals.json deleted)

Design status: accepted by the operator 2026-11-20 21:35:08; column lists and DDL in
`data/analysis/CRP-358/DataDesign-Proposals-NoBlob-Draft.md` section 5. Prose columns live as `.md` files under
`docs/Proposals/_blobs/<nnn>_<CRP-ID>/`, linked both ways (`proposal_texts` row -> file; file frontmatter `CRP-ID` + `column_name` -> row).

#### Design delta 2026-12-01 00:00:00 (exact round trip; additive; accepted by the operator 2026-12-01 00:00:00)

The shape analysis of `proposals.json` (366 records, 86 columns, read 2026-12-01 00:00:00) showed that the accepted draft
cannot reproduce the file exactly. The export must equal `proposals.json` in types, key presence and values (key
order ignored); for that the draft gets these additions. Nothing in the draft is removed or renamed except
`proposal_null_columns`, which is generalized.

1. `proposal_state_history` gets the 12 further keys found in history entries as columns. NULL means the key was
   absent (no entry holds a null value).
2. `proposal_null_columns` becomes `proposal_column_kinds`: one row only where a record deviates from the column
   type: present with null (`null`), list column held as one string (`str`; 6 `affected_repos`, 4
   `affected_apps`), `state_history` held as one object (`dict`; 15 records), `id` as string (`str`; CRP-175),
   `primary_app` as int (`int`; BUG-200).
3. `document_summary` (1 record, nested lists and object) is stored as
   `_blobs/<nnn>_<CRP-ID>/document_summary.json`; `proposal_texts` names it like the `.md` files.
4. Review cohorts: `stopped_members` entries are text (`detail`; `proposal_id` NULL); the list and object values of
   `completion_audit` (`review_receipts`, `member_ids`) go to `review_cohort_audit_items`; scalar audit values stay
   in `review_cohort_audit`.

```sql
CREATE TABLE proposal_state_history (
    crp_id                   TEXT NOT NULL REFERENCES proposals(crp_id),
    seq                      INTEGER NOT NULL,
    state                    TEXT NOT NULL,
    timestamp                TEXT NOT NULL,
    user                     TEXT NOT NULL,
    note                     TEXT,
    from_state               TEXT,
    to_state                 TEXT,
    progress_state           TEXT,
    revision                 INTEGER,
    cohort_id                TEXT,
    cohort_gate              TEXT,
    synchronization_outcome  TEXT,
    reason                   TEXT,
    reinstatement            INTEGER CHECK (reinstatement IN (0, 1)),
    concrete_change_requests INTEGER CHECK (concrete_change_requests IN (0, 1)),
    changes                  TEXT,
    repair                   TEXT,
    PRIMARY KEY (crp_id, seq)
);

-- replaces proposal_null_columns: rows only for records that deviate from the column type
CREATE TABLE proposal_column_kinds (
    crp_id      TEXT NOT NULL REFERENCES proposals(crp_id),
    column_name TEXT NOT NULL,
    kind        TEXT NOT NULL CHECK (kind IN ('null', 'str', 'int', 'dict')),
    PRIMARY KEY (crp_id, column_name)
);

-- list and object values of a cohort completion audit (review_receipts: item_key = repository; member_ids: item_key NULL)
CREATE TABLE review_cohort_audit_items (
    cohort_id  TEXT NOT NULL REFERENCES review_cohorts(cohort_id),
    key        TEXT NOT NULL,
    seq        INTEGER NOT NULL,
    item_key   TEXT,
    value      TEXT,
    value_kind TEXT NOT NULL CHECK (value_kind IN ('null', 'text', 'bool', 'int', 'real')),
    PRIMARY KEY (cohort_id, key, seq)
);
```

```mermaid
erDiagram
    proposals ||--o{ proposal_column_kinds : "type deviations"
    proposals ||--o{ proposal_values : "list values"
    proposals ||--o{ proposal_dates : "lifecycle dates"
    proposals ||--o{ proposal_state_history : "history"
    proposals ||--o{ proposal_documents : "document paths"
    proposals ||--o{ proposal_events : "audit objects"
    proposals ||--o{ proposal_texts : "prose files"
    proposal_texts ||--|| BUNDLE_BLOB_FILE : "two-way link"
    proposals ||--o{ review_cohorts : "prime of"
    review_cohorts ||--o{ review_cohort_members : "members"
    proposals ||--o{ review_cohort_members : "member in"
    review_cohorts ||--o{ review_cohort_repositories : "repositories"
    review_cohorts ||--o{ review_cohort_gates : "gate history"
    review_cohort_gates ||--o{ review_cohort_gate_members : "member lists"
    review_cohorts ||--o{ review_cohort_audit : "completion audit"
    review_cohorts ||--o{ review_cohort_audit_items : "audit lists"
    proposals ||--o{ review_obligations : "obligations"
    review_obligations ||--o{ review_obligation_reasons : "observed reasons"
    strategies ||--o{ strategy_crps : "links"
    proposals ||--o{ strategy_crps : "linked by"

    proposals {
        INTEGER id PK
        TEXT crp_id UK
        TEXT title
        TEXT state
        TEXT progress_state
        TEXT bundle_dir
        TEXT created_at
        TEXT pushed_at
        TEXT more_scalars "about 50 typed columns"
    }
    proposal_column_kinds {
        TEXT crp_id PK,FK
        TEXT column_name PK
        TEXT kind
    }
    proposal_values {
        TEXT crp_id PK,FK
        TEXT column_name PK
        INTEGER seq PK
        TEXT value
    }
    proposal_dates {
        TEXT crp_id PK,FK
        TEXT state PK
        INTEGER seq
        TEXT at
    }
    proposal_state_history {
        TEXT crp_id PK,FK
        INTEGER seq PK
        TEXT state
        TEXT timestamp
        TEXT user
        TEXT note
        TEXT more_keys "12 further entry keys"
    }
    proposal_documents {
        TEXT crp_id PK,FK
        TEXT source PK
        TEXT kind PK
        TEXT path
    }
    proposal_events {
        TEXT crp_id PK,FK
        TEXT event PK
        TEXT key PK
        INTEGER seq
        TEXT value
        TEXT value_kind
    }
    proposal_texts {
        TEXT crp_id PK,FK
        TEXT column_name PK
        TEXT file_path UK
    }
    BUNDLE_BLOB_FILE {
        TEXT path "docs/Proposals/_blobs/nnn_CRP-ID/column_name.md or .json"
        TEXT frontmatter "CRP-ID, column_name"
    }
    ledger_settings {
        TEXT key PK
        TEXT value
        TEXT value_kind
        TEXT updated_at
    }
    review_cohorts {
        TEXT cohort_id PK
        INTEGER prime_proposal_id FK
        TEXT state "one open"
        TEXT created_at
        TEXT closed_at
    }
    review_cohort_members {
        TEXT cohort_id PK,FK
        INTEGER proposal_id PK,FK
        INTEGER seq
    }
    review_cohort_repositories {
        TEXT cohort_id PK,FK
        TEXT repository PK
        INTEGER seq
    }
    review_cohort_gates {
        TEXT cohort_id PK,FK
        INTEGER gate_seq PK
        TEXT gate
        TEXT required_state
        TEXT timestamp
    }
    review_cohort_gate_members {
        TEXT cohort_id PK,FK
        INTEGER gate_seq PK,FK
        TEXT list PK
        INTEGER seq PK
        INTEGER proposal_id
        TEXT detail
    }
    review_cohort_audit {
        TEXT cohort_id PK,FK
        TEXT key PK
        INTEGER seq
        TEXT value
        TEXT value_kind
    }
    review_cohort_audit_items {
        TEXT cohort_id PK,FK
        TEXT key PK
        INTEGER seq PK
        TEXT item_key
        TEXT value
    }
    review_obligations {
        INTEGER entry_seq PK
        TEXT obligation_id
        INTEGER proposal_id FK
        TEXT repository
        TEXT status
        TEXT bcr_identity
    }
    review_obligation_reasons {
        INTEGER entry_seq PK,FK
        INTEGER seq PK
        TEXT reason
    }
    strategies {
        TEXT strategy_id PK
        TEXT title
        TEXT state
    }
    strategy_crps {
        TEXT strategy_id FK
        TEXT crp_id FK
        TEXT goal_role
    }
```

`ledger_settings` stands alone (ledger-wide values). `strategies` / `strategy_crps` are implemented (section 2.3).

#### As implemented (2026-12-01 00:00:00, `tools/lcm_proposal_store.py`)

The DDL in the tool is authoritative; it differs from the draft and the delta above in these details, all found by
the round-trip check against the real ledger:

- `proposal_column_kinds.kind` also takes `bool` and `list` (empty list held by a record).
- `proposal_documents` gets `seq` (key order of `docs` / `documents`); `path` is nullable (2 records hold a null plan
  and walkthrough).
- `review_cohort_audit.value_kind` also takes `list` and `dict` (the row that owns the items in
  `review_cohort_audit_items`).
- Review obligations: the same `obligation_id` occurs once per review round (CRP-277 twice, CRP-346 three times). Key is
  `entry_seq INTEGER PRIMARY KEY` (ledger order); `obligation_id` is not unique; no unique constraint on
  `(proposal_id, repository)` (index only); `review_obligation_reasons` is keyed by `entry_seq`.
- Prose line ends are normalized to LF (9 values held CR); the text files are LF only.
- `proposals.details` stays filled with the same text as `details.md` (existing column, never dropped); `raw_json` is
  no longer written since step 5 (column kept, empty text; it is NOT NULL).
- Step 5 (2026-12-01 00:00:00): proposals.json is deleted (last copy `scratch/CRP-358/proposals.json`); readers get the export
  (`Get-ProposalStore`, `Read-LcmProposalDocument`, daemon `GET /proposals.json`); `sync_proposals_db.py`: `sync` from
  the live JSON reports retired, `verify` checks the store, `query` filters the export.
- New `proposals` columns: every scalar of the mapping table section 2 of the draft (typed TEXT / INTEGER / boolean
  INTEGER); `created_at` holds the record key `timestamp`.
- Step 4 (2026-12-01 00:00:00): keys written by the lifecycle tools that no stored record held yet are columns too: text
  `immediate_recovery_started_at`, `immediate_recovery_ended_at`, `retired_at`, `final_result`, `status_note`; integer
  `parent_crp_id`, `regression_depth`, `negative_priority`; boolean `quality_checks_deferred`; list
  `immediate_recovery_trigger_bugs` (`proposal_values`); prose `bcr_notes`, `immediate_recovery_reason`,
  `retirement_reason`, `disposition_reason`. An unknown record key still stops the import (no silent loss).

Verification (2026-12-01 00:00:00): export equals `proposals.json` for 366 records, 9 cohorts, 24 obligation rounds; 475 text
links consistent; dump -> restore -> export identical; two dumps byte-identical.

### 2.5 Governance Tables (CRP-398, 2026-12-14 00:00:00)

Data that `modules/ProposalManager.psm1` held as code before CRP-398 lives in tables of `proposals.db`. Storage rules of
CRP-358 apply (no blobs in tables, texts as files linked both ways, `.sql` publish projection, restructuring backup
before any schema change in `scratch/db-backups/`, no column dropped).

#### 2.5.1 Lifecycle vocabulary (T1): generated from the rule

The lifecycle table of `LCM_AI/.agents/rules/ProposalReviewFlowPolicy.md` is the authority (rules in place are docs,
operator 2026-12-10 00:00:00). `lifecycle_states`, `lifecycle_actions` and `lifecycle_transitions` are its generated working copy,
never edited by hand: `tools/lcm_lifecycle_tables.py` rebuilds them whenever the SHA-256 of the rule file differs from
`lifecycle_source.sha256` (checked on every read through `export`, local disk first). A transition change is therefore
always a rule change (ADMINMODE, RULE-AUTH-002), never a database edit. Own table data (not part of the rule):
`lifecycle_aliases` and the columns `legacy_progress_state` / `legacy_disposition` / `description` of
`lifecycle_states`, kept per state across rebuilds.

```sql
CREATE TABLE lifecycle_source (
    source_path TEXT PRIMARY KEY,            -- 'LCM_AI/.agents/rules/ProposalReviewFlowPolicy.md'
    sha256      TEXT NOT NULL,               -- hash of the rule file the tables were built from
    built_at    TEXT NOT NULL
);
CREATE TABLE lifecycle_states (
    state                 TEXT PRIMARY KEY,
    sort_order            INTEGER NOT NULL UNIQUE,   -- main path of the rule (suggested -> ... -> pushed), then table order
    terminal              INTEGER NOT NULL CHECK (terminal IN (0, 1)),  -- 1 = no next state
    legacy_progress_state TEXT,                      -- own data: derived compatibility column progress_state
    legacy_disposition    TEXT,                      -- own data: derived compatibility column disposition
    description           TEXT
);
CREATE TABLE lifecycle_actions (
    state      TEXT NOT NULL REFERENCES lifecycle_states (state),
    action     TEXT NOT NULL,
    next_state TEXT REFERENCES lifecycle_states (state),  -- NULL: the rule table does not pair actions with next states
    seq        INTEGER NOT NULL,                          -- order of the rule cell
    PRIMARY KEY (state, action)
);
CREATE TABLE lifecycle_transitions (
    from_state TEXT NOT NULL REFERENCES lifecycle_states (state),
    to_state   TEXT NOT NULL REFERENCES lifecycle_states (state),
    rule_ref   TEXT NOT NULL,   -- rule file and cell kind: (table) / (revision route) / (resume_state)
    seq        INTEGER NOT NULL,
    PRIMARY KEY (from_state, to_state)
);
CREATE TABLE lifecycle_aliases (
    alias            TEXT NOT NULL,
    alias_kind       TEXT NOT NULL CHECK (alias_kind IN ('legacy_state', 'progress_state', 'action', 'model_action')),
    state            TEXT REFERENCES lifecycle_states (state),  -- legacy_state / progress_state: target state;
                                                                -- model_action: the state offering the action
    canonical_action TEXT,                                      -- action: the rule action the alias stands for
    seq              INTEGER NOT NULL,
    PRIMARY KEY (alias_kind, alias),
    CHECK ((alias_kind = 'action' AND canonical_action IS NOT NULL) OR (alias_kind <> 'action' AND state IS NOT NULL))
);
```

Symbolic cells of the rule table are resolved from the rule itself: "revision route" = the states of the section
*Reinstating Delivered CRPs* ("MUST return to `suggested`" / "`in_progress`"); "the recorded `resume_state`" = every
state that offers the action `hold`; "terminal" = no next state; "view-only actions defined by the lifecycle model" =
`view` plus the model actions of `lifecycle_aliases` (`create-linked-bug` on `rejected`, kept by BUG-364). Action aliases:
`reopen`, `resume` -> `continue` (valid where the alias itself is not an action of the state; `reopen` stays a rule
action of `verified` and `in_review`). Seeded 2026-12-14 00:00:00 from the former module literals: 11 legacy states, 10 progress
values, 10 legacy column pairs (held -> `blocked`, BUG-348).

Consistency check (`lcm_lifecycle_tables.py --action check`, run by `Complete-Review.ps1` before any commit and as a
read-only report by `Invoke-LCM_Maintenance.ps1`): rule table = every other rule in place that has a lifecycle table
(`LCM_AI/.agents/rules/*.md`, `LCM_AI/.claude/rules/**`, `AGENTS.md`, `GEMINI.md`, `CLAUDE.md` of LCM_AI) = tables = code
(no state list, per-state table row or alias map literal in `ProposalManager.psm1`, `FailureModeAnalysis.psm1`,
`Complete-Review.ps1`, `Invoke-MacriumDailyBcrBaseline.ps1`, `Invoke-ProposalAction.ps1` and the two lifecycle tests).

#### 2.5.2 Item kinds (T2)

```sql
CREATE TABLE item_kinds (
    kind             TEXT PRIMARY KEY,                 -- 'CRP', 'BUG'
    id_prefix        TEXT NOT NULL UNIQUE,             -- prefix of the ledger id (CRP-nnn, BUG-nnn)
    default_priority INTEGER NOT NULL CHECK (default_priority BETWEEN 0 AND 10),  -- CRP 5, BUG 6 (BUG-380 B14)
    flow_mode        TEXT NOT NULL CHECK (flow_mode IN ('standard', 'doit')),
    always_proceed   INTEGER NOT NULL CHECK (always_proceed IN (0, 1)),
    bundle_kind      TEXT NOT NULL                     -- kind word of the bundle folder <nnn>_<bundle_kind>-<Slug>
);
```

`New-LCM_Proposal` still decides the kind (origin `bug`, id `BUG-...` or `[BUG]` in the title); everything after that
comes from the row; an explicit `-Priority` wins over `default_priority`.

#### 2.5.3 Document templates (T3)

```sql
CREATE TABLE document_templates (
    template_id TEXT PRIMARY KEY,
    kind        TEXT NOT NULL,           -- Specification, Plan, Walkthrough, Architecture, Requirements, Implementation
    file_path   TEXT NOT NULL UNIQUE     -- LCM_Inventory/docs/DataDesign-Proposals/blobs/templates/<template_id>.md
);
```

Storage rule 3 (texts not tied to an item): `docs/DataDesign-Proposals/blobs/templates/<template_id>.md`, linked both
ways (row -> file; file frontmatter `template_id` + `kind` -> row). The body is the text after the frontmatter without
the final newline, so leading and trailing blank lines are kept exactly. Placeholders `{{Name}}` are filled in one pass
by `Expand-LcmDocumentTemplate` (`modules/ProposalCatalogData.psm1`); a placeholder without a value stops the scaffold.
16 templates: `proposal-specification`, `proposal-plan`, `proposal-walkthrough` (bundles); `app-split-*`,
`app-section-*`, `app-doc-*` (Architecture / Requirements / Implementation), `app-default-*-body`, `app-index-section`
(Apps). `lcm_catalog_tables.py --action sync-templates` registers the files (rows follow the disk), `check` reports a
broken link. Templates are reviewed as documents.

#### 2.5.4 App catalog (T4, RULE-DOC-007)

Replaces `data/catalog/apps.json` (deleted 2026-12-14 00:00:00; its one entry, the LCM_AI master, was migrated) and the
referenced but never created `data/catalog/contracts.json`.

```sql
CREATE TABLE apps (
    repo         TEXT NOT NULL,
    number       INTEGER NOT NULL CHECK (number >= 0),        -- 0 = master tripartite architecture of the repository
    app_id       TEXT NOT NULL,                               -- 'Master' or 'App: <n>'
    title        TEXT NOT NULL,
    doc_layout   TEXT NOT NULL CHECK (doc_layout IN ('MasterRoot', 'Directory', 'InDocument')),
    directory    TEXT NOT NULL,
    arch_defined INTEGER NOT NULL CHECK (arch_defined IN (0, 1)),
    req_defined  INTEGER NOT NULL CHECK (req_defined IN (0, 1)),
    impl_defined INTEGER NOT NULL CHECK (impl_defined IN (0, 1)),
    is_master    INTEGER NOT NULL CHECK (is_master IN (0, 1)),
    synced_at    TEXT NOT NULL,
    PRIMARY KEY (repo, number)
);
CREATE TABLE app_constituents (                               -- Constituent Manifest rows and DOX-annotated files
    repo        TEXT NOT NULL,
    number      INTEGER NOT NULL,
    seq         INTEGER NOT NULL,
    path        TEXT NOT NULL,
    role        TEXT NOT NULL,
    entrypoints TEXT NOT NULL,
    test_suite  TEXT NOT NULL,
    PRIMARY KEY (repo, number, seq),
    FOREIGN KEY (repo, number) REFERENCES apps (repo, number) ON DELETE CASCADE
);
CREATE TABLE app_contracts (                                  -- registered inter-App contracts (RULE-DOC-007 item 7)
    repo          TEXT NOT NULL,
    number        INTEGER NOT NULL,
    contract_name TEXT NOT NULL,
    contract_kind TEXT NOT NULL,                              -- Cmdlet, Schema, REST, Broadcast
    description   TEXT,
    PRIMARY KEY (repo, number, contract_name),
    FOREIGN KEY (repo, number) REFERENCES apps (repo, number) ON DELETE CASCADE
);
```

`Sync-LcmAppCatalog` (`modules/LcmAppCatalog.psm1`) scans and imports through `lcm_catalog_tables.py import-apps`: the
rows of the scanned repositories are replaced (a scan without `-Repo` replaces every catalogued repository; apps.json
kept only the last scan); contracts of an App that the scan no longer finds leave with it. Readers get the former
apps.json shape (`title`, `updated_at`, `total_apps`, `apps`) from `export-apps` (Control Hub payload, `Get-LcmAppCatalog`).
The catalog lives in the `proposals.db` of the workspace a call names (`-WorkspaceRoot`), so sandbox workspaces and tests
keep their own catalog. Status 2026-12-14: `app_contracts` is defined, no contract is registered yet.

## 3. Indexing Strategy

Indexes of the live store:

```sql
CREATE INDEX idx_live_review_runs_crp ON live_review_runs(crp_id);
CREATE UNIQUE INDEX idx_one_open_cohort ON review_cohorts(state) WHERE state = 'open';
CREATE INDEX idx_proposals_is_active ON proposals(is_active);
CREATE INDEX idx_proposals_is_historical ON proposals(is_historical);
CREATE INDEX idx_proposals_lcm_version ON proposals(lcm_version);
CREATE INDEX idx_proposals_origin_repo ON proposals(origin_repo);
CREATE INDEX idx_proposals_priority ON proposals(priority);
CREATE INDEX idx_proposals_state ON proposals(state);
CREATE INDEX idx_review_obligations_item ON review_obligations(proposal_id, repository);
CREATE INDEX idx_strategy_crps_crp_id ON strategy_crps(crp_id);
CREATE INDEX idx_strategy_crps_strategy_id ON strategy_crps(strategy_id);
```

---

## 4. Views

The store has no views; the former `v_active_proposals` and `v_version_summary` are not present.

### 4.3 Live review tables

`live_review_runs` (one run per item: `run_id`, `crp_id`, start, finish, state `open` / `passed` / `failed` /
`dispositioned` / `superseded`) and `live_review_steps` (step, expected result, Gate 0 clause, result, disposition,
note) hold the operator live reviews (`tools/lcm_live_review.py`, CRP-386).

---

## 5. Tools & Synchronization Utilities

| Tool | Path | Responsibility |
| :--- | :--- | :--- |
| **`sync_proposals_db.py`** | [`tools/sync_proposals_db.py`](../tools/sync_proposals_db.py) | High-speed synchronization between `proposals.json`, `proposals.db`, and `proposals.sql`. |
| **`lcm_status_control.py`** | `tools/lcm_status_control.py` | Typed state, preview and execution of lifecycle, cohort, workspace switch and priority actions for the Control Hub (CRP-266); it never writes the ledger itself. |
| **`lcm_readiness.py`** | `tools/lcm_readiness.py` | Readiness of an item for a forward transition (BUG-467). |
| **`lcm_proposal_store.py`** | `tools/lcm_proposal_store.py` | Blob-free ledger: import of the document into columns, child tables and text files; export; round-trip verify (CRP-358). |
| **`lcm_db_store.py`** | `tools/lcm_db_store.py` | Generic store engine of proposals.db and tools.db: publish projection (dump at push), rebuild (restore at pull), restructuring backups, row/text-file check (CRP-358; absorbed `lcm_db_backup.py`). |
| **`lcm_lifecycle_tables.py`** | `tools/lcm_lifecycle_tables.py` | Lifecycle tables generated from the rule table; export for `LcmLifecycleData.psm1`; consistency check at COMPLETE (CRP-398, section 2.5.1). |
| **`lcm_catalog_tables.py`** | `tools/lcm_catalog_tables.py` | Item kinds, document templates (two-way links) and App catalog tables; export / import / check (CRP-398, sections 2.5.2-2.5.4). |
| **`Sync-LcmProposalsDb.ps1`** | [`tools/Sync-LcmProposalsDb.ps1`](../tools/Sync-LcmProposalsDb.ps1) | PowerShell wrapper and CI/CD quality gate validation script. |
| **`Invoke-ProposalAction.ps1`** | [`tools/Invoke-ProposalAction.ps1`](../tools/Invoke-ProposalAction.ps1) | Primary CLI dispatcher mutating proposal states, cohorts, and triggering database sync. |
| **`Test-LcmProposalsDb.Tests.ps1`** | [`tests/Test-LcmProposalsDb.Tests.ps1`](../tests/Test-LcmProposalsDb.Tests.ps1) | Pester verification suite validating schema, constraints, and dual-state sync parity. |
