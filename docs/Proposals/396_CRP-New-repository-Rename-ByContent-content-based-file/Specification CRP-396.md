# Specification: CRP-396

Module: docs/Proposals/396_CRP-New-repository-Rename-ByContent-content-based-file/Specification CRP-396.md  
Purpose: New repository Rename_ByContent (content-based file renaming)  
Path: LCM_Inventory/docs/Proposals/396_CRP-New-repository-Rename-ByContent-content-based-file/Specification CRP-396.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-09 22:44:37

```yaml
CRP-ID: CRP-396
Title: New repository Rename_ByContent (content-based file renaming)
Scope: Rename_ByContent (new), LCM_Inventory (inventory registration)
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 22:44:37
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent

Create the new LCM-governed repository `Rename_ByContent` in `Git_Repositories`. It renames files (account statements first, any text-based source later) from values extracted from their content and filename, driven only by `NamePatterns.json`; new banks, accounts or document types need no code change.

The operator first design is stored verbatim in [reference/Requirements-draft-2026-12-09.md](reference/Requirements-draft-2026-12-09.md) and becomes `Rename_ByContent/docs/Requirements.md` with the adaptations in section 3. The live configuration `D:\OneDrive\Documents\Briefe\Auszüge\NamePatterns.json` already exists and equals the draft example (checked 2026-12-09 00:00:00).

- Review: this Specification (sections 5 and 6 new at Gate 2) and the Walkthrough (deviations made without the
  operator: interpreter, `.githooks` junction, root `.gitignore` entry). No Implementation Plan (nothing beyond
  this Specification).
- Q1 decided 2026-12-09: Python (section 4). The draft PowerShell sections apply in their Python form (section 3, A11-A13).

## 2. Gate 0 Contract

### Target State

1. `Git_Repositories/Rename_ByContent/` exists as a local Git repository with the LCM layout of a governed repo (reference: `VolumeInventory`):
   - `README.md` (executive summary, usage), `AGENTS.md` (`Elevation: User`), `.gitattributes` (LF; CRLF only for cmd/bat), `.gitignore`, `.agents` and `.githooks` junctions like the other governed repos (BUG-395 shared hook set).
   - `docs/Requirements.md` (the draft, adapted per section 3), `docs/Architecture.md` (end-user view, flow diagram), `docs/Implementation.md` (functions, signatures, config schema, test traceability).
   - `src/rename_by_content.py` (Python, standard library only), `Rename_ByContent.cmd` trampoline (calls the registered interpreter `D:\Tools\Python314\python.exe`, never bare
     `python`; no `.venv`, the tool needs no packages, RULE-PY-010), `config/NamePatterns.sample.json` (copy of the draft example), `tests/` (stdlib `unittest`, temp-dir fixtures, no access to the live OneDrive folder).
2. The tool fulfills every requirement of the draft: profiles (all enabled or `-Profile`), `FileNameRegex` discovery, `-Recurse`, PDF via `PdfToText.exe`, `.txt/.md/.csv/.log` read directly, `ContentExtract` / `NameExtract` (first capture group), tokens `{Year}`, `{Statement}`, `{Statement:00}`, `{Account}` plus every `NameExtract` key, invalid-character replacement with `_`, `SkipOKNames`, conflict suffix `-01`, `-02`, ..., per-file error isolation, minimal console output, dry run (`--dry-run`, the Python form of `-WhatIf`).
3. The repository is registered in `LCM_Inventory/data/inventory.json` by `Invoke-LCM_Audit.ps1` (never by hand, RULE-EFF-003). Repo version 1.0.0 for every component; the main docs (README, Requirements, Architecture, Implementation) state
   `Version: 1.0.0 (LCM Baseline: 10.8.4)` (operator convention 2026-12-09, section 7).

### Invariants and Exit Criteria

- E1 Runs with the registered workspace Python 3.14 through the trampoline; no third-party packages.
- E2 Syntax gate: `python -m py_compile` clean; JSON via `ConvertFrom-Json`; `.cmd` ASCII, `@echo off`, CRLF; all other files UTF-8 without BOM, LF; Python source ASCII only.
- E3 `unittest` tests cover each draft requirement (one test group per draft section); 100 % pass.
- E4 Live dry run `--dry-run` against the real `HanseaticBank` and `BankPSD` folders lists the intended renames without changing any file; the operator live test then runs without `--dry-run` (guided in chat, results in the Walkthrough).
- E5 No file is ever overwritten or deleted; a failed file leaves its original name untouched.
- E6 Tripartite docs and DOX headers present (RULE-DOC-001/003); Gate 2 via BCR.

### Explicit Non-Goals

- ~~No GitHub remote and no push of the new repo in this CRP.~~ Changed by operator decision 2026-12-09: publish
  the new repository to GitHub, public after a check for sensitive information (section 7).
- No OCR for scanned PDFs without a text layer (they produce "Pattern not found").
- No file log; output is the console only, as drafted.
- No changes to the live `NamePatterns.json` (operator-owned data).
- No onboarding tool: `Invoke-LCMOnboardRepo.ps1` and `templates/repo-scaffold/` do not exist yet (CRP-298); the scaffold is built by hand after `VolumeInventory`.
- Default Non-Goal: cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Adaptations of the Draft (decided, for review)

| # | Draft | Specified | Reason |
|:--|:--|:--|:--|
| A1 | `Docs/Requirements/Rename_ByContent.md`, `Source/`, `Tests/` | `docs/Requirements.md` + `Architecture.md` + `Implementation.md`, `src/`, `tests/`, trampoline in the repo root | LCM governed layout, RULE-DOC-001 |
| A2 | Default root contains `ü` | Source stays ASCII (`\u00fc` escape); config and text files are read with explicit UTF-8 (`utf-8-sig` tolerates a BOM) | ASCII-default rule; no dependence on the console code page |
| A3 | Config path fixed | New option `--config-path`, default `<root-path>\NamePatterns.json` | Tests and other roots need another config; default unchanged |
| A4 | Profile `Path` | Relative to `--root-path` (absolute accepted) | Matches the existing folder layout |
| A5 | Missing token -> empty string | Applies to `NameExtract` tokens. A `ContentExtract` value not found -> `Warning: <key> not found`, file not renamed | A name like `-00 Visa.pdf` would destroy information; the draft lists "Statement not found" as a warning |
| A6 | (not stated) | After token replacement, repeated spaces collapse to one and the name is trimmed | Empty tokens leave double spaces |
| A7 | `SkipOKNames` "matching the target naming convention" | Match regex derived from `TargetPattern`: literals escaped, `{Year}` = `\d{4}`, `{Statement:00}` = `\d{2,}`, `{Statement}` = `\d+`, `{Account}` = literal `AccountName`, other tokens = `.+?`, optional `-\d{2}` suffix, any extension | Makes the draft examples (`2024-03 Visa-01.pdf`) skip without opening the file |
| A8 | (not stated) | File already carrying its computed target name -> `Skipped`, no suffix | Prevents `X.pdf` -> `X-01.pdf` on re-runs when `SkipOKNames` is false |
| A9 | File matched by `FileNameRegex` with unsupported extension | `Warning: no reader for <ext>`, skipped | Error isolation; readers are a future extension point |
| A10 | `PdfToText.exe` call | `PdfToText.exe <pdf> <temp.txt>`, temp file deleted afterwards; output encoding verified against a real statement before implementation is final | Encoding of the BC5 PdfToText output is unknown |
| A11 | Parameters `-RootPath -Profile -PdfToTextPath -Recurse -WhatIf` | `--root-path --profile --pdftotext-path --recurse --dry-run` (+ `--config-path`), same defaults | Python CLI convention (argparse) |
| A12 | "PowerShell Compatibility", "PowerShell Requirements" (StrictMode, ShouldProcess) | Python rules of the workspace (`lang/PythonRules`): type hints, `main()` entry, exit code 0 / 1 when any file failed; dry run prints `Would rename:` instead of `Renamed:` | Q1 = Python |
| A13 | Text files read with `Get-Content -Raw` | Read whole file as UTF-8; on decode error fall back to cp1252 | German bank CSV exports are often ANSI |

## 4. Operator Decisions

- **Q1 Implementation language (decided 2026-12-09: Python).** Operator preferred Python or Go and left the choice to Claude. Python chosen because:
  - The configured regexes are .NET style. Python `re` supports the same features (lookarounds, backreferences); Go `regexp` (RE2) does not, so future `NamePatterns.json` entries could fail in Go without a code change being possible.
  - Workspace direction: Python for tools, Go for daemons; this is a run-and-exit tool, no daemon.
  - No build step or binary to version; the trampoline hides the interpreter path either way.
- **Test framework (decided 2026-12-09: stdlib `unittest`).** pytest is not installed in `.venv`; all existing
  LCM Python tests use `unittest`. pytest as workspace runner -> carried into CRP-374 (future work).

## 5. Gate 2 Operator Decisions

- **Q2 BankPSD configuration (operator data, live `NamePatterns.json`).** The tool works; the live BankPSD profile
  does not fit the real statements (dry run 2026-12-09: 142 of 142 PDFs "Statement, Year not found"). PdfToText
  yields `Kontoauszug` / `erstellt am <date> <time>` / `Nr. 8/2026` - no colon, three lines. Tested on a scratch
  copy (live file untouched):
  - content patterns `Kontoauszug[\s\S]{0,80}?Nr\.\s*(\d+)\s*/\s*20\d{2}` and
    `Kontoauszug[\s\S]{0,80}?Nr\.\s*\d+\s*/\s*(20\d{2})`;
  - `FileNameRegex` `.*Nr\.\d+.*\.pdf$` (only numbered statements; without it 3 balance confirmations
    `Saldenbestaetigung` were taken as statement 01);
  - result: 87 renames, 1 warning (`<account>_2023 Nr.011...`, other layout), 4 conflict suffixes `-01` (the same
    statement downloaded twice: 2022-05, 2022-12, 2023-01, 2023-08 of account <account>).
  - Options: A = Claude writes these three values into the live file on this instruction; B = the operator edits the
    file; C = BankPSD stays as it is (HanseaticBank only for now).
  - **Decided 2026-12-09: HanseaticBank only.** The operator: the BankPSD folder also holds non-statement files and
    a subfolder not meant for renaming; banks change their formats whenever they choose; all other banks are ignored
    for now. The live `NamePatterns.json` was reduced to the HanseaticBank profile by Claude on this instruction
    (backup of the previous file kept in the session scratchpad). The read-only survey of the other folders
    (BankPSD name-only, Advanzia, BerlinerBank, Consors, ING; comdirekt, OpenBank, Trade Republic without statements)
    showed that all of them fit the existing tool without code change; it is not carried further (operator decision).

## 6. Live Test

| # | Action | Expected | Gate 0 |
|:--|:--|:--|:--|
| 1 | `Rename_ByContent.cmd --dry-run --profile HanseaticBank` | 37 `Would rename`, 0 errors, names `YYYY-NN Visa.pdf` | E4 |
| 2 | `Rename_ByContent.cmd --profile HanseaticBank` | 37 `Renamed`, still 37 files in the folder | E4, E5 |
| 3 | Open two renamed statements | Statement number and year in the PDF equal the name | T2 |
| 4 | Run step 2 again | 37 `Skipped`, nothing renamed (SkipOKNames) | T2 |
| 5 | After Q2: `Rename_ByContent.cmd --dry-run --profile BankPSD` | Matches the Q2 result (option A/B), or unchanged warnings (C) | E4 |

## 7. Operator Acceptance (2026-12-09 00:00:00)

- Live test accepted (run 2, steps 1-4 passed, step 5 skipped by Q2). Removed on instruction (option A): the duplicates
  `2026-05 Visa-01.pdf` and `2026-06 Visa-01.pdf` (byte-identical to their originals, checked again right before
  deletion; 35 files remain) and the rollback map.
- ~~Repository version 1.0.0 for all its components.~~ Superseded the same day (option B): PUBLISH refuses a
  governed repository that is not converged to the active LCM version, so the repository carried 10.8.4 for a
  while (commit `ea8db60`). That premise was wrong: PUBLISH holds every governed repository outside the LCM core by
  default, whatever its version (BUG-389, `Get-LCM_UnconvergedPushRepositories`). Corrected the same day on operator
  instruction: all components 1.0.0, the main docs `Version: 1.0.0 (LCM Baseline: 10.8.4)` (convention as in
  HaSSD06_Inventory). First push: one-time `git push -u origin main` by the operator's
  explicit permission (option A), because PUBLISH needs an existing upstream branch.
- Publish to GitHub as `rgbigel/Rename_ByContent`, visibility public: the operator made it conditional on a check for
  sensitive information. Check by Claude: no personal data, account numbers or e-mail addresses in the repository;
  the one real document number used as an example (README, one test) was replaced by the fictional `12345678`; the
  remaining number `5512345678` is the fictional example of the operator draft. Account numbers and document numbers
  in this bundle are masked (LCM_Inventory is public).
