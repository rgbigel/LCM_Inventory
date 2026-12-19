# LCM Tool Catalog Database Design Specification

Module: docs/DataDesign-Tools.md  
Purpose: Authoritative data architecture, SQLite schema, constraints, views, and dual-state projection invariants for the LCM Tool Catalog.  
Path: LCM_Inventory/docs/DataDesign-Tools.md  
Authors: Rolf, LCM_AI Governance  
Version: 10.8.12  
Status: Authoritative Data Specification  
Date: 2026-12-19 19:52:08  

---

## 1. Executive Summary & Purpose

The **LCM Tool Catalog Database** (`tools.db`) serves as the structured relational catalog powering **`ShowTools`** (`ToolExplorer.html` / `Show-ToolIntents.ps1`), command trampolines (`DoT/`), and execution gateway lookups (`run.cmd`). Governed by `CRP-323`, this store replaces the heavy in-memory parsing of `tool_catalog.json` (~6,000 lines) with a high-performance SQLite engine operating under the **Dual-State Projection Architecture**:
- **Binary Runtime Engine (`data/tools/tools.db`)**: Local, git-ignored SQLite database enabling microsecond filter preset execution and column filtering.
- **Publish Projection (`data/tools/tools.sql`)**: written only at push (`Invoke-LCM_Push.ps1` step 2a) so the pushed state can be rebuilt from the remote; rebuilt into `tools.db` at pull (`--action restore`, git hooks `post-checkout` / `post-merge`); no other use (operator 2026-11-20). Status (CRP-358, 2026-11-20 17:31:10): `config/tool_catalog.json` and `config/tool_intents.json` are retired and deleted; the tables are the only tool store.
- **Go Engine Target**: Structured specifically for zero-copy memory mapping and native Go CLI compilation (`showtools.exe`).

---

## 2. Table Schemas & Constraints

### 2.1 Table: `tools`
Stores all discovered executable tools, short-name trampolines, parameters, and orthogonal classifications.

```sql
CREATE TABLE IF NOT EXISTS tools (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    intent_id INTEGER UNIQUE, -- Structured Block-Allocated Identifier (-99..-1, 1..99, 1000..9999)
    name TEXT NOT NULL,
    short_name TEXT NOT NULL,
    subsystem TEXT NOT NULL,
    category TEXT NOT NULL,
    audience TEXT NOT NULL,
    admin INTEGER NOT NULL DEFAULT 0 CHECK(admin IN (0, 1)),
    no_exit INTEGER NOT NULL DEFAULT 0 CHECK(no_exit IN (0, 1)),
    type TEXT NOT NULL,
    description TEXT NOT NULL,
    example TEXT,
    relative_path TEXT NOT NULL UNIQUE,
    parameters_json TEXT,
    dependencies_json TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

#### Constraints & Data Integrity:
- **`intent_id` (UNIQUE)**: Structured integer block allocation (-99..-1 for catch-all, 1..99 for sequential run, 1000..9999 for categorized tiers).
- **`relative_path` (UNIQUE)**: Canonical relative file path (e.g. `SystemConfiguration\Source\@00-RegKeyDefaultTypeSet.cmd`).
- **`short_name` (NOT NULL)**: Clean short alias used for command trampoline generation in `DoT/`.
- **`subsystem` (TEXT NOT NULL)**: Enforces assignment to authoritative Subsystem, eliminating arbitrary folder grouping.
- **`category` (TEXT NOT NULL)**: Restricts categories to condensed functional domains; eliminates legacy non-categories (`Utility`, `Role`).
- **`audience` (TEXT NOT NULL)**: Strictly partitioned into `User`, `Maintenance`, or `Internal`.
- **`admin` (BOOLEAN CHECK)**: Declares whether execution requires Administrator UAC elevation (`RULE-ELEV-001`).

---

### 2.2 Table: `runtimes` (CRP-366, RULE-PY-010)

Interpreter registry: the one place that names which executable runs LCM code. Paths inside the git root are stored relative to it (CRP-253 sandboxing); machine tools outside it stay absolute. Owned by the database, not by the JSON catalog: the catalog sync never deletes it; `ensure_runtimes()` in `tools/sync_tool_catalog_db.py` creates it and inserts missing seed rows; the SQL dump (`data/tools/tools.sql`) carries the current rows as `INSERT OR REPLACE`.

```sql
CREATE TABLE IF NOT EXISTS runtimes (
    runtime_key TEXT PRIMARY KEY,
    executable_path TEXT NOT NULL,
    purpose TEXT NOT NULL,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

| runtime_key | executable_path (seed) | Purpose |
|:---|:---|:---|
| `python` | `D:\Tools\Python314\python.exe` | LCM tools, gates, DoT trampolines and AI ad-hoc scripts |
| `python-venv` | `.venv\Scripts\python.exe` (relative to the git root) | Only code that needs the workspace venv packages; always named explicitly |

Tooling: `tools/Get-LcmRuntime.py get <key>` / `list` / `set <key> <path> --purpose` (set only on operator instruction); PowerShell callers `Get-LcmRuntimePath` (`modules/LcmRuntimeAtoms.psm1`); `Update-ToolCatalog.ps1` writes the resolved path into every Python trampoline.

### 2.3 Store columns (CRP-358)

Additive columns; no field was dropped.

| Table | Column | Meaning |
|:---|:---|:---|
| `tools` | `role` TEXT, `domain` TEXT, `intent_elevated` INTEGER | catalog fields that had no column (reconciliation `data/analysis/CRP-358/tool_catalog.md`) |
| `tools` | `parameters_json`, `dependencies_json` | legacy JSON text, kept (never drop) but no longer written; superseded by the child tables below |
| `tool_intents` | `parameters` | legacy JSON text, kept but no longer written; superseded by `intent_parameters` |
| `tool_intents` | `atom_id` INTEGER | the atom that runs the intent (`atoms.atom_id`) |
| `_lcm_tools_db_metadata` | keys `intents_version`, `intents_description`, `intents_updated_at`; `intent_call_statistics_reliable_since` (CRP-358 / BUG-375, operator 2026-12-09 Q1 B) | header of the intents document; the intent call statistics (`tool_intents.call_count`, `last_called_at`, `last_duration_ms`) recorded before that timestamp are polluted by test runs and kept as they are, marked unreliable |

No document blobs (operator 2026-11-20): lists are child tables; text belongs in `.md` / small `.json` files linked two-way from the tables.

```sql
CREATE TABLE IF NOT EXISTS tool_aliases (tool_id INTEGER NOT NULL, position INTEGER NOT NULL, alias TEXT NOT NULL,
    PRIMARY KEY (tool_id, position));
CREATE TABLE IF NOT EXISTS tool_parameters (tool_id INTEGER NOT NULL, position INTEGER NOT NULL, name TEXT NOT NULL,
    type TEXT, mandatory INTEGER NOT NULL DEFAULT 0 CHECK (mandatory IN (0, 1)), default_value TEXT,
    default_kind TEXT NOT NULL DEFAULT 'null' CHECK (default_kind IN ('null', 'text', 'bool', 'int', 'real')),
    description TEXT, PRIMARY KEY (tool_id, position));
CREATE TABLE IF NOT EXISTS tool_dependencies (tool_id INTEGER NOT NULL, position INTEGER NOT NULL,
    dependency TEXT NOT NULL, PRIMARY KEY (tool_id, position));
CREATE TABLE IF NOT EXISTS intent_parameters (intent_id INTEGER NOT NULL, position INTEGER NOT NULL, name TEXT NOT NULL,
    value TEXT, value_kind TEXT NOT NULL DEFAULT 'text' CHECK (value_kind IN ('null', 'text', 'bool', 'int', 'real')),
    PRIMARY KEY (intent_id, position));
```

### 2.4 Atoms (CRP-363, `data/analysis/CRP-363/DataDesign-Atoms-Draft.md`)

```sql
CREATE TABLE IF NOT EXISTS atoms (
    atom_id INTEGER PRIMARY KEY AUTOINCREMENT,
    script_path TEXT NOT NULL,          -- relative to the git root, forward slashes, lower case
    entry_point TEXT,                   -- NULL = the whole script
    tool_id INTEGER NOT NULL,           -- owning tool (tools.id); a tool owns 1..n atoms
    elevated INTEGER NOT NULL DEFAULT 0 CHECK (elevated IN (0, 1)),  -- the elevation authority (CRP-343)
    required_switch TEXT,               -- explicit field; NULL until a catalog entry declares one
    runtime_key TEXT,                   -- runtimes.runtime_key; 'python' for .py, NULL for native
    archived_at TEXT,                   -- archive mark; rows are never deleted
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_atoms_script_entry ON atoms(script_path, COALESCE(entry_point, ''));
CREATE TABLE IF NOT EXISTS atom_permissions (tool_id INTEGER NOT NULL, atom_id INTEGER NOT NULL, PRIMARY KEY (tool_id, atom_id));
CREATE TABLE IF NOT EXISTS atom_calls (caller_tool_id INTEGER NOT NULL, atom_id INTEGER NOT NULL, source_path TEXT NOT NULL,
    source_line INTEGER NOT NULL, PRIMARY KEY (caller_tool_id, atom_id, source_path, source_line));
```

- Derived on every store write (`rebuild_atoms`): one atom per intent script, owned by the `tools` row of the same file; an atom whose script disappeared is archived; `atom_permissions` maps the catalog list `tool_atom_permissions` (intent keyed, kept) to atoms.
- `atom_calls` holds the full call graph: every store write (`rebuild_atoms`) replaces it with the call scan of `tools/lcm_atom_calls.py` (scanned calls of atoms in the catalog tool sources, CRP-363 T3; state 2026-12-15: 179 calls from 71 tools to 81 atoms).
- View `v_atoms`: one row per atom with owning tool, level (0 TBD, 1 granted, 2 controlled, 3 admin), intent keys, permitted callers, scanned callers (`callers`, CRP-363 T3) and the conflict flag (`elevated = 1` while the owning tool is below level 3). Readers: `Show-Atoms.py` (ShowAtoms), the intents export (`tool_level`, `tool_level_text`, `atom_elevated` per intent for ShowToolIntents, CRP-363 T4).
- State at migration (2026-11-20): 330 atoms, 85 elevated, 6 permissions, 0 conflicts.

### 2.6 Standard Display Registry (CRP-410, `tools/lcm_display_registry.py`)

```sql
CREATE TABLE IF NOT EXISTS standard_displays (
    display_id TEXT PRIMARY KEY,         -- e.g. tools, hub, home
    title TEXT NOT NULL,
    macro TEXT,                          -- operator macro, e.g. ShowTools
    renderer_path TEXT NOT NULL,         -- git-root relative; its tools row gives the subsystem
    render_arguments TEXT,               -- switches for the renderer besides -NoLaunch (e.g. -DatesMode, -Html)
    template TEXT,                       -- technical name shown on the home page
    artifact_path TEXT,                  -- git-root relative page the daemon serves
    routes TEXT,                         -- comma-separated; the first one is canonical
    display_aliases TEXT,                -- further display ids (e.g. intents)
    significance INTEGER NOT NULL UNIQUE,-- order on the home page (0 = home itself)
    parent_display_id TEXT,              -- hierarchy; NULL = top level of its subsystem group
    caller_display_id TEXT,              -- set when outside settings are needed first: call-up opens the caller page
    caller_anchor TEXT,                  -- section of the caller page (failure-analysis: home#snapshots)
    listed INTEGER NOT NULL DEFAULT 1 CHECK (listed IN (0, 1)),      -- 0 = not a row of the home page (home)
    renderable INTEGER NOT NULL DEFAULT 1 CHECK (renderable IN (0, 1)),
    data_views TEXT,                     -- CRP-382: comma-separated data service views; set = live display
    archived_at TEXT,                    -- archive mark; rows are never deleted
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

- Owned by the database like `runtimes`: every store write inserts the missing seed rows (never overwrites) and
  rewrites the export `data/tools/standard_displays.json` (rows with resolved `subsystem` and `back_url`); the
  DO daemon and the PowerShell display modules read the export (no SQLite access of their own).
- Back target (`back_url`): the parent's canonical route; a top-level display goes to `/home#<subsystem>`; home none.
- Check (`lcm_display_registry.py`, part of `sync_tool_catalog_db.py --action verify`): home row present, parents
  and callers exist, no parent cycle, routes and ids unique, renderable rows have an artifact.
- State 2026-12-15: 13 rows (home + 12 listed: 10 LCM_Inventory, 1 LCM_Supervision, 1 HaSSD06), 0 findings.
- `data_views` (CRP-382, added 2026-12-19 by `ensure_schema` with `hub` = `proposals,documents` and `dates` =
  `proposals`; restructuring backup `scratch/db-backups/tools-20261219_172304_387868.sql`): a display with data
  views is live (data from the data service `tools/lcm_data_service.py`, no render on a data change). The export
  also carries `data_views` as a list and `template_path` (the file after ' / ' in `template`, below the assets
  folder of the renderer's repository, when it exists).
- S4 (2026-12-19): every store write fills `data_views` where it is NULL (`DATA_VIEWS`: `tools` = `tool_catalog`,
  `tool_intents` = `intents`, `atoms` = `atoms`, `home` = `home`, `strategies` = `strategies,proposals`); a value in
  the table, also an empty one (display not live), is kept. The export carries `format_paths` (`FORMAT_SOURCES` in
  `lcm_display_registry.py`, e.g. `LCM_Inventory/modules/LcmToolCatalog.psm1` for `tools`): further files whose change
  is a format change. Check: every format source exists.
- CRP-419 (2026-12-19): seed row `live_review` (Live Review, `ShowLiveReview`, `tools/Show-LiveReview.py`,
  `/live_review,/livereview`, significance 13, parent `hub`, `data_views` = `live_review`); 14 rows, 0 findings.
### 2.5 Entity Relationship Diagram (implemented, CRP-358 / CRP-363)

```mermaid
erDiagram
    tools ||--o{ tool_aliases : "has"
    tools ||--o{ tool_parameters : "has"
    tools ||--o{ tool_dependencies : "has"
    tools ||--o{ atoms : "owns"
    runtimes |o--o{ atoms : "runs"
    atoms ||--o{ tool_intents : "started by"
    tool_intents ||--o{ intent_parameters : "has"
    tools ||--o{ atom_permissions : "may call"
    atoms ||--o{ atom_permissions : "permitted"
    tools ||--o{ atom_calls : "calls"
    atoms ||--o{ atom_calls : "called"
    tools ||--o{ tool_atom_permissions : "lists (by relative_path)"

    tools {
        INTEGER id PK
        TEXT relative_path UK
        TEXT name
        TEXT short_name
        TEXT subsystem
        INTEGER admin "level 0..3"
        TEXT role
        TEXT domain
        INTEGER intent_elevated
    }
    tool_aliases {
        INTEGER tool_id PK,FK
        INTEGER position PK
        TEXT alias
    }
    tool_parameters {
        INTEGER tool_id PK,FK
        INTEGER position PK
        TEXT name
        TEXT type
        INTEGER mandatory
        TEXT default_value
        TEXT default_kind
        TEXT description
    }
    tool_dependencies {
        INTEGER tool_id PK,FK
        INTEGER position PK
        TEXT dependency
    }
    atoms {
        INTEGER atom_id PK
        TEXT script_path UK
        TEXT entry_point UK
        INTEGER tool_id FK
        INTEGER elevated
        TEXT required_switch
        TEXT runtime_key FK
        TEXT archived_at
    }
    tool_intents {
        INTEGER id PK
        TEXT intent_key UK
        INTEGER atom_id FK
        TEXT script
        TEXT trampoline
        INTEGER elevated
        INTEGER call_count
        TEXT last_called_at
    }
    intent_parameters {
        INTEGER intent_id PK,FK
        INTEGER position PK
        TEXT name
        TEXT value
        TEXT value_kind
    }
    atom_permissions {
        INTEGER tool_id PK,FK
        INTEGER atom_id PK,FK
    }
    atom_calls {
        INTEGER caller_tool_id PK,FK
        INTEGER atom_id PK,FK
        TEXT source_path PK
        INTEGER source_line PK
    }
    tool_atom_permissions {
        INTEGER id PK
        TEXT tool_relative_path UK
        TEXT intent_key UK
    }
    runtimes {
        TEXT runtime_key PK
        TEXT executable_path
        TEXT purpose
    }
```

Not shown: `_lcm_tools_db_metadata` (key/value bookkeeping) and the legacy JSON-text columns kept per the
never-drop rule (`tools.parameters_json`, `tools.dependencies_json`, `tool_intents.parameters`).

## 3. Indexing Strategy

B-Tree indexes optimize single-click filter presets and interactive search across `ShowTools`:

```sql
CREATE INDEX IF NOT EXISTS idx_tools_audience ON tools(audience);
CREATE INDEX IF NOT EXISTS idx_tools_subsystem ON tools(subsystem);
CREATE INDEX IF NOT EXISTS idx_tools_category ON tools(category);
CREATE INDEX IF NOT EXISTS idx_tools_shortname ON tools(short_name);
CREATE INDEX IF NOT EXISTS idx_tools_admin ON tools(admin);
```

---

## 4. Views & Filter Preset Queries

### 4.1 View: `v_user_tools` (Preset: User / Default)
Returns only tools intended for daily operator execution (`Audience = 'User'`), reducing the visual catalog to the ~30 primary commands.

```sql
CREATE VIEW IF NOT EXISTS v_user_tools AS
SELECT 
    id, short_name, name, subsystem, category, admin, description, example, relative_path
FROM tools
WHERE audience = 'User'
ORDER BY short_name ASC;
```

### 4.2 View: `v_developer_tools` (Preset: Developer / NoInternals)
Provides the full subsystem engineering toolset across `User` and `Maintenance`, while keeping internal runtime engines hidden unless explicitly selected.

```sql
CREATE VIEW IF NOT EXISTS v_developer_tools AS
SELECT 
    id, short_name, name, subsystem, category, audience, admin, description, example, relative_path
FROM tools
WHERE audience IN ('User', 'Maintenance')
ORDER BY subsystem ASC, short_name ASC;
```

### 4.3 View: `v_maintenance_tools` (Preset: Maintenance)
Focuses exclusively on system parameters, invariant enforcers, hardware controls, and repair utilities.

```sql
CREATE VIEW IF NOT EXISTS v_maintenance_tools AS
SELECT 
    id, short_name, name, subsystem, category, admin, description, example, relative_path
FROM tools
WHERE audience = 'Maintenance'
ORDER BY subsystem ASC, short_name ASC;
```

---

## 5. Tools & Database Synchronization Utilities

| Tool | Path | Responsibility |
| :--- | :--- | :--- |
| **`Update-ToolCatalog.ps1`** | [`tools/Update-ToolCatalog.ps1`](../tools/Update-ToolCatalog.ps1) | Primary AST scanner discovering scripts, extracting parameters, and generating `DoT/` trampolines. |
| **`sync_tool_catalog_db.py`** | `tools/sync_tool_catalog_db.py` | The only writer and reader of the tool store (CRP-358): `export` / `import` (`--store catalog\|intents`), `record-call`, `sync` (schema, atoms), `verify` (integrity), `dump` (`tools.sql`, at push only), `restore` (`tools.sql` -> `tools.db`, at pull), `migrate` (one-time JSON reconciliation from `--json-dir`, done 2026-11-20). `LCM_TOOLS_DB_PATH` redirects it to an isolated copy for tests. PowerShell callers use `Get-LcmToolStoreDocument` / `Save-LcmToolStoreDocument` (`modules/LcmToolCatalog.psm1`). |
| **`lcm_db_backup.py`** | `tools/lcm_db_backup.py` | Restructuring backups (CRP-358): full SQL backup to `scratch/db-backups/` before any schema change or rebuild; `--purge` (run by `COMPLETE`), `--list`, `--backup`. Not a publish projection. |
| **`Sync-LcmToolCatalogDb.ps1`** | `tools/Sync-LcmToolCatalogDb.ps1` | PowerShell quality gate and CI/CD wrapper for the tool catalog database. |
| **`Show-ToolIntents.ps1`** | [`tools/Show-ToolIntents.ps1`](../tools/Show-ToolIntents.ps1) | CLI entrypoint querying `tools.db` directly to render text tables or launch `ToolExplorer.html`. |
| **`Test-LcmToolCatalogDb.Tests.ps1`** | `tests/Test-LcmToolCatalogDb.Tests.ps1` | Pester test suite verifying schema constraints, dual-state sync, and view definitions. |
