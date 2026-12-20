# Rationale: PowerShellStandardsPolicy

Module: docs/Rules/PowerShellStandardsPolicy.md  
Purpose: Rationale, history and examples of PowerShellStandardsPolicy (non-normative; the normative text is `.agents/rules/PowerShellStandardsPolicy.md`, CRP-339).  
Path: LCM_AI/docs/Rules/PowerShellStandardsPolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/PowerShellStandardsPolicy.md`, the rule file decides.

---

---
name: PowerShellStandardsPolicy
description: Authoritative PowerShell coding standards enforcing StrictMode array wrapping, approved verb compliance, string interpolation safety, pipeline hygiene, and Pester v5 syntax.
globs: "*.ps1,*.psm1,*.psd1"
---
# File: PowerShellStandardsPolicy.md

Module: PowerShellStandardsPolicy  
Purpose: Defines mandatory PowerShell 7 (pwsh) standards for strict mode resilience, verb compliance, string interpolation, intermediate code execution, and pipeline hygiene.  
Path: .agents/rules/PowerShellStandardsPolicy.md  
Authors: Rolf, LCM_AI Governance  
Version: 10.8.4  
Content-Since: 10.8.3  
Status: Authoritative Policy  
Date: 2026-12-19 20:30:54

---

## 1. Governance Rules

### RULE-PS-001: Safe Collection & Array Handling under StrictMode
Under `Set-StrictMode -Version Latest`, PowerShell disables scalar property virtualization. Accessing `.Count` or `.Length` on a scalar result that does not natively define it throws a `PropertyNotFoundException`.
- **Mandatory Invariant**: All command outputs, function returns, or expressions that may yield `$null`, a single scalar item, or an array `MUST` be wrapped in the array subexpression operator `@(...)` before evaluating `.Count`, accessing indices, or iterating.
- **Correct**:
  ```powershell
  $items = @(Get-ChildItem -Path $targetPath -Filter *.md)
  if ($items.Count -gt 0) { ... }
  ```
- **Forbidden**:
  ```powershell
  $items = Get-ChildItem -Path $targetPath -Filter *.md
  if ($items.Count -gt 0) { ... }  # Throws PropertyNotFoundException if 1 item returned
  ```

---

### RULE-PS-002: Approved Microsoft Verb Compliance
All exported module cmdlets and public functions `MUST` strictly adhere to standard Microsoft approved verbs (`Get-Verb`).
- **Canonical Naming**: Use approved prefixes (`Get`, `Set`, `New`, `Update`, `ConvertFrom`, `Resolve`, `Invoke`, `Add`, `Remove`, `Test`, `Export`, `Format`).
- **Legacy & Domain Aliases**: If a legacy or colloquial name is desired (e.g., `Sync-CRJunctions`, `Parse-ProposalIdExpression`), the canonical implementation `MUST` use an approved verb (e.g., `Update-CRJunctions`, `Resolve-ProposalIdExpression`), and expose the legacy name via `Set-Alias -Name <Legacy> -Value <Canonical>` and `Export-ModuleMember -Alias`.

---

### RULE-PS-003: Colon-Safe String Interpolation & Boundary Delimitation
When interpolating a variable immediately followed by a colon (`:`) within any double-quoted string, error message, or inline `-Command` execution block, developers and AI agents `MUST` delimit the variable using `${var}:` or `$($var):`, or use explicit string concatenation (`'Prefix ' + $var + ':'`) or format operator (`"{0}:" -f $var`).
- **Rationale**: PowerShell treats `$var:` as an unclosed scope qualifier or drive specification (like `$env:`, `$script:`, `$global:`), causing a fatal `ParserError: Variable reference is not valid. ':' was not followed by a valid variable name character.`
- **Universal Scope Mandate**: This rule applies with zero exception to **all ad-hoc, intermediate, or one-liner inline commands** (e.g., `Write-Error "Error in $f:"` is strictly forbidden).
- **Correct**:
  ```powershell
  Write-Error "AST error in ${f}: $($errors | Out-String)"
  Write-Host ("Created Proposal #{0}: {1}" -f $newId, $Title)
  Write-Host "Created Proposal #$($newId): $Title"
  Write-Host ('AST error in ' + $f + ':')
  ```
- **Forbidden**:
  ```powershell
  Write-Error "AST error in $f: $errors"         # Throws ParserError ($f: treated as drive scope)
  Write-Host "Created Proposal #$newId: $Title"  # Throws ParserError
  ```
- **Mechanical Linter Pattern**: Any occurrence of `\$[a-zA-Z0-9_]+:(?!\/\/|[a-zA-Z])` within double-quoted strings or inline code is a quality gate violation.

---

### RULE-PS-004: Pester v5 Hyphenated Assertion Syntax
All test assertions in `*.Tests.ps1` files `MUST` utilize Pester v5 hyphenated assertion operators per repository quality gates (`Assert-PesterV5Syntax`).
- **Correct**: `Should -Be`, `Should -Not -BeNullOrEmpty`, `Should -BeGreaterThan`, `Should -Throw`.
- **Forbidden**: Legacy unhyphenated assertions (`Should Be`, `Should Not BeNullOrEmpty`).

---

### RULE-PS-005: StrictMode & ErrorAction Defaults
Every production script and module file `MUST` declare strict execution defaults at the beginning of the file:
```powershell
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
```

---

### RULE-PS-006: Pipeline Hygiene & Identifier Formatting
- **Assign `$_` First**: In complex `ForEach-Object` pipeline blocks, assign `$_` or `$PSItem` to an explicitly named local variable immediately before nested operations.
- **Function Pipeline Hygiene (Libraries & Atoms)**: In module functions, cmdlets, and library atoms that return values, unneeded command output `MUST` be suppressed using `| Out-Null`, `[void]`, or `$null = ...` to prevent corrupting caller return streams.
- **Interactive CLI & User Scripts Exemption**: User-facing execution scripts, CLI tools, diagnostics, and reports are **exempt** from pipeline suppression for intentional console output, status reporting, and table rendering (`Write-Host`, `Format-Table`, progress messages).
- **ASCII-Only Identifiers**: Variable, parameter, and function names must be strictly ASCII-only (umlauts and special characters permitted only in string literals and comments).

---

### RULE-PS-007: Test Suite Elevation Gating & Runtime Normalization
1. **Pre-Flight Elevation Check**: Test files asserting administrative or privileged capabilities `MUST` inspect `[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrator')` during `BeforeAll`.
2. **Graceful Skip Invariant**: Tests that require Administrator privileges `MUST NOT` attempt live writes when running under an unprivileged user context. They `MUST` either:
   - Gracefully skip live execution (`-Skip:$(-not $isAdmin)`), OR
   - Restrict in-process validation strictly to AST parsing and declarative schema checks, delegating live execution to `Invoke-ElevatedTest.ps1`.
3. **Block Scoping**: `BeforeAll` and `AfterAll` blocks `MUST ALWAYS` reside strictly inside `Describe` or `Context` blocks to ensure compatibility across test runners.

---

### RULE-PS-008: Mandatory File Header Metadata & Date Invariant
All PowerShell scripts (`*.ps1`, `*.psm1`, `*.psd1`) `MUST` contain a standardized metadata header containing the canonical fields:
- `Module`: Canonical module or script identifier.
- `Purpose`: Brief 1-2 sentence description of functionality.
- `Path`: Canonical absolute or repository-relative path.
- `Authors`: Author names and/or AI engine attribution.
- `Version`: Semantic version or date-based version (`YYYY-MM-DD` or `MAJOR.MINOR.PATCH`).
- `Date`: Modification date (`YYYY-MM-DD`).

**Date & Version Update Invariants**:
- **Date Invariant**: Whenever an existing script is modified, the `Date:` field `MUST` be updated to the current date/timestamp (`YYYY-MM-DD` or `YYYY-MM-DD HH:mm:ss`). AI agents `MUST NOT` leave stale dates upon modifying script files.
- **Single-Commit Version Increment Invariant**: Whenever a script or module is modified under a CRP, BUG, or FIX, its version number `MUST` only be incremented **ONCE** across the editing cycle leading up to its associated review-acceptance commit (`COMPLETE`; strictly bound to that commit, not to `push` and not to checkpoint commits (`RULE-REV-001` item 7)). Intermediate edits, turns, or iterations prior to committing `MUST NOT` repeatedly increment the version. The version is incremented again `ONLY IF` that script or module is modified again in a subsequent commit cycle after a commit has taken place.

**Canonical Header Format**:
```powershell
<#
.SYNOPSIS
    Brief summary.
.DESCRIPTION
    Module: <ScriptOrModuleName>
    Purpose: <Description>
    Implementation Choices (<CRP-ID>): <Architectural decisions, trade-offs, and rationale>
    Path: <Path>
    Authors: <Author>
    Version: <Version>
    Date: <YYYY-MM-DD>
.NOTES
    Caveats: <Runtime constraints, elevation boundaries, timeout behaviors, and failure modes>
#>
```

---

### RULE-PS-009: Mandatory Structured Tool Logging & Summary Invariants
All PowerShell automation tools performing system mutations, diagnostics, remediations, repairs, or administrative tasks `MUST`:
1. **Persistent Audit Logging & Timestamp Precision**: Automatically write a timestamped log file (named `<ToolName>-yyyyMMdd_HHmmss.log`) to the repository-scoped `logs/` directory or `LCM_Inventory/data/logs/lcm/` (with fallback to `$env:TEMP/lcm/logs/` if repository logs are unavailable or unwritable) with at least second-level precision (`yyyy-MM-dd HH:mm:ss` or `yyyy-MM-dd HH:mm:ss.fff`). The minute-level format (`YYYYMMDD_HHMM`) is restricted strictly to assistant chat response headers and `MUST NOT` be used in tools or log entries.
2. **Structured Log Levels**: Classify every message using standard log levels: `[INFO]`, `[WARN]`, `[ERROR]`, `[DEBUG]`, `[ACTION]`, `[SUMMARY]` (converging on the `LCM_Shared/Logging` standard).
3. **Mandatory `[SUMMARY]` Footer**: Emit a standardized terminal and log summary block upon completion displaying:
   - Tool name
   - Version number
   - Execution status (`COMPLETED` / `FAILED`)
   - Exact log file path on disk
   - Execution timestamp (including at least seconds: `yyyy-MM-dd HH:mm:ss`)
4. **Detailed Inspection Support (`-ShowAll`)**: Tools must support `-ShowAll` / `-Detailed` to expose granular step-by-step diagnostic telemetry to the interactive terminal.

---

### RULE-PS-010: Mandatory `-h` / `-Help` CLI Parameter Support
All standalone PowerShell scripts, diagnostic tools, and CLI automation utilities `MUST`:
1. **Explicit Help Parameter**: Declare `[Alias('h', '?')][switch]$Help` in the `param(...)` block.
2. **Help Intercept & Exit**: When `-h`, `-Help`, or `-?` is passed, the tool `MUST` display a comprehensive, clean usage help screen (detailing synopsis, parameter reference table, and copy-paste examples) and exit cleanly without executing any mutation actions or throwing `ParameterBindingException`.
3. **Caller Admin Dependency Disclosure & Anti-Staleness**: In conformance with `RULE-ELEV-007`, if a script delegates to, orchestrates, or depends upon any tool requiring administrative privileges (`Admin = $true`), its help screen and `.DEPENDENCIES` header block `MUST` explicitly declare that administrative dependency. Conversely, when the dependency is removed or decoupled, the help documentation `MUST` be updated immediately to purge the stale administrative reference.

---

### RULE-PS-011: Interactive Desktop Dispatch Invariant (Session 1 Routing)
All PowerShell scripts, automation tools, and diagnostic reporters that launch interactive GUI applications, web browser dashboards, text editors (Notepad/Notepad++), File Explorer windows, or visible terminal consoles on behalf of the user `MUST`:
1. **Interactive Session Isolation Awareness**:
   Never assume script execution is running inside the interactive desktop. When executed from background agent sessions, IDE workers, or automated task runners (Session 0), raw `Start-Process` invocations are isolated and completely invisible on the user's physical screen.
2. **Mandatory Desktop Dispatch Routing**:
   Desktop GUI execution `MUST` be routed through the DO gateway (`LCM_Inventory\DoT\do.exe` / `do.cmd`) communicating with the background Session 1 Desktop Daemon on port 9876:
   ```powershell
   $doExe = "LCM_Inventory\DoT\do.exe"
   if (Test-Path $doExe) {
     & $doExe "explorer.exe `"$htmlPath`"" | Out-Null
   } else {
     Start-Process $htmlPath
   }
   ```
3. **Privileged GUI Elevation**:
   When launching tools requiring administrative elevation in the interactive session, route through `do.exe "<command>" -elevated` rather than relying on in-process `Start-Process -Verb RunAs`.
4. **Applies Universally To**:
   - HTML Dashboards (`TOOLS_VIEWER.html`, `INVENTORY_VIEWER.html`, `CMD_FOLDER_ANALYSIS.html`)
   - File Explorers (`explorer.exe /select,"<Path>"`)
   - Text Editors (`notepad.exe`, `notepad++.exe`)
   - Interactive Consoles & Terminals (`wt.exe`, `pwsh.exe -NoExit`)

---

### RULE-PS-012: Prohibition of Bare Inline `(if ...)` in Command Invocations
PowerShell parses parentheses `(...)` as an expression group. In PowerShell syntax, `if`, `switch`, and `foreach` are **language statements**, not expressions.
- **The Failure**: Placing a bare `(if (...) { ... } else { ... })` inside a command argument causes the parser to treat `if` as a cmdlet/function name, throwing:
  `The term 'if' is not recognized as a name of a cmdlet, function, script file, or executable program.`
- **Mandatory Invariant**:
  1. **Primary Standard (Pre-assignment - Recommended)**: Pre-calculate the conditional value into an explicitly named local variable immediately before invoking the command.
     ```powershell
     $targetSubsystem = if ($Group -ne 'All') { $Group } else { 'LCM' }
     Build-LcmToolIndexHtml -Subsystem $targetSubsystem
     ```
  2. **Subexpression `$()` Standard**: If evaluated inline, developers `MUST` prefix with the subexpression operator `$(`:
     ```powershell
     Build-LcmToolIndexHtml -Subsystem $(if ($Group -ne 'All') { $Group } else { 'LCM' })
     ```
  3. **PowerShell 7+ Ternary Operator**: Use standard ternary syntax `($cond ? $trueVal : $falseVal)`:
     ```powershell
     Build-LcmToolIndexHtml -Subsystem ($Group -ne 'All' ? $Group : 'LCM')
     ```
- **Strictly Forbidden**:
  ```powershell
  Build-LcmToolIndexHtml -Subsystem (if ($Group -ne 'All') { $Group } else { 'LCM' })  # Fatal Parser Error
  ```

---

### RULE-PS-013: Module Import Parameter Compliance (`Import-Module -Name`)
Unlike filesystem cmdlets (`Get-Content`, `Test-Path`, `Set-Content`), `Import-Module` does `NOT` accept a `-LiteralPath` parameter.
- **Mandatory Invariant**: Always use `-Name` or positional path when importing `.psm1` or `.psd1` files:
  ```powershell
  Import-Module -Name $modulePath -Force
  ```
- **Forbidden**:
  ```powershell
  Import-Module -LiteralPath $modulePath -Force  # ParameterBindingException
  ```

---

### RULE-PS-014: High-Performance NTFS Permission & Smart Inheritance Standard
Brute-force file-by-file recursion (`icacls /T`, `takeown /R`) across entire storage volumes causes millions of redundant disk writes and extreme execution latency (15-45 minutes).
- **Mandatory Invariant**:
  1. Scripts managing NTFS security descriptors `MUST` establish container and object inheritance (`(OI)(CI)(F)`) on parent/root nodes and re-enable clean inheritance (`/inheritance:e`) to allow child objects to inherit permissions dynamically in 0ms.
  2. Explicit `icacls` or `takeown` executions `MUST` be targeted specifically to directory nodes where inheritance is severed or blocked (`Acl.AreAccessRulesProtected == $true`), explicit `DENY` rules are present, or directory links (junctions, symbolic links) require `/L` link-level authorization.
  3. Blind whole-volume recursive rewriting across millions of healthy inheriting files is strictly prohibited.

---

### RULE-PS-015: Variable String Interpolation and Colon Boundaries
The bare syntax `"$var:"` inside double-quoted strings is **strictly prohibited** to avoid PowerShell scope-provider collisions (`ParserError`). PowerShell parses `$identifier:` as an unclosed scope qualifier (`$global:`, `$script:`, `$env:`, drive provider `C:`), causing a fatal parse error at script load time.

- **Mandatory Invariants**:
  1. **Brace Delimitation**: Whenever an interpolated variable is immediately followed by a colon or any non-identifier character that would ambiguate the variable boundary, enclose the variable name in curly braces:
     ```powershell
     Write-Host "Verified Baseline Resolution: [${commitSha}: $commitMsg]"
     Write-Host "Drive root: ${driveLetter}:\\"
     ```
  2. **Format String Alternative**: Use PowerShell format strings as a fully safe alternative for structured output:
     ```powershell
     Write-Host ("Verified Baseline Resolution: [{0}: {1}]" -f $commitSha, $commitMsg)
     ```
  3. **Sub-Expression for Object Properties**: Object property access and nested expressions inside double-quoted strings `MUST` always use sub-expression syntax:
     ```powershell
     Write-Host "Status: $($result.Status) at $($result.Timestamp)"
     ```

- **Strictly Forbidden**:
  ```powershell
  Write-Host "Baseline: [$commitSha: $commitMsg]"   # ParserError — $commitSha: treated as scope qualifier
  Write-Host "Drive: $driveLetter:\\"               # ParserError — $driveLetter: treated as drive provider
  Write-Host "Value: $obj.Property"                 # Silent failure — expands $obj then appends literal '.Property'
  ```

---

### RULE-PS-016: Single-Quoted Here-String Invariant for Inline & Intermediate Code
When an AI agent or automated script invokes PowerShell commands via `pwsh -Command` (intermediate code execution in chat or orchestration), multi-line script blocks, path-bearing commands, and nested string interpolations `MUST` be enclosed in **single-quoted here-strings** (`@' ... '@`).
- **Rationale**: Double-quoted command strings unescape outer quotes and mangle backslashes (`\`) prematurely during CLI argument parsing, triggering fatal `ParserError` or `ParameterBindingException` (`A positional parameter cannot be found that accepts argument...`).
- **Mandatory Invariant**:
  ```powershell
  pwsh -NoProfile -Command @'
    $target = 'Git_Repositories'
    Write-Host "Target: $target"
  '@
  ```
- **Forbidden**: Passing multi-line or path-heavy scripts via double-quoted strings (`pwsh -Command "..."`).

---

### RULE-PS-017: Lock-Free Concurrency & FileShare Invariant
When inspecting, reading, or hashing files in active, synchronized, or cloud-mirrored directories (such as `D:\GDrive\`, `.gemini\`, or live daemon roots), file handles `MUST NOT` be opened with exclusive locks (`FileShare.None`).
- **Mandatory Read Pattern**: Employ explicit `[System.IO.FileStream]` with `[System.IO.FileShare]::ReadWrite` or non-exclusive readers:
  ```powershell
  $fs = [System.IO.FileStream]::new($file, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
  try {
      $hashBytes = $sha256.ComputeHash($fs)
  } finally {
      $fs.Dispose()
  }
  ```
- **Mandatory Write Pattern**: Writes to shared or synced paths `MUST` use atomic temporary file staging (`.tmp` $\rightarrow$ `[System.IO.File]::Move($tmp, $dest, $true)`) wrapped in an exponential backoff retry loop (minimum 3 attempts).

---

### RULE-PS-018: Reparse Point & Link Shell Extension (LSE) Safe Deletion Invariant
NTFS directory junctions and symbolic links represent discrete filesystem reparse pointers.
- **Mandatory Invariant**: Deleting a link or link `MUST NEVER` invoke naive recursive deletion (`Remove-Item -Recurse -Force`) without reparse verification, as some PowerShell engines traverse into the link and delete physical target files.
- **Safe Deletion**:
  1. Inspect the reparse attribute: `$item.Attributes -band [System.IO.FileAttributes]::ReparsePoint`.
  2. Call `.Delete()` directly on the filesystem item: `(Get-Item -LiteralPath $path -Force).Delete()`.
  3. Or delegate to Windows shell / Link Shell Extension (LSE) tools or `cmd /c rmdir $path`.

---

### RULE-PS-019: Universal Scope Invariant (Script & Intermediate Code Parity)
The PowerShell standards codified in this policy (`RULE-PS-001` through `RULE-PS-018`) apply with **equal force to both permanent repository scripts (`*.ps1`, `*.psm1`) and ad-hoc intermediate command blocks (`pwsh -Command`)**.
- The AI agent `MUST NOT` relax coding hygiene, error handling, strict typing, or parameter safety when generating inline or temporary execution blocks.
- **Runtime Host Mandate**: The workspace engine is **PowerShell 7 (`pwsh`) exclusively**. Invoking legacy `powershell.exe` (Windows PowerShell 5.1) is strictly prohibited. Modern PS7 features (`||`, `&&`, ternary `? :`, null-coalescing `??`) are fully authorized and preferred.

---

### RULE-PS-020: Class Dependency Runspace Pre-loading for AST Validation
When performing static AST validation on PowerShell scripts that utilize custom classes as type annotations, all prerequisite class definition files must be dot-sourced into the runspace before invoking `[System.Management.Automation.Language.Parser]::ParseFile()`.
- **Rationale**: PowerShell's AST parser cannot resolve custom type tokens unless the type is already loaded in the active runspace, throwing false-positive syntax errors.

---

### RULE-PS-021: Mandatory Pre-Handoff AST Syntax Gate & Zero-Assumption Testing Invariant
Whenever a permanent repository script (`*.ps1`, `*.psm1`, `*.psd1`) or test file is created or modified by an AI agent or developer:
1. **Mandatory Pre-Handoff AST Parse Gate**: The agent `MUST` validate the script using PowerShell's native AST parser `[System.Management.Automation.Language.Parser]::ParseInput()` before declaring a task complete, proposing completion, or handing control back to the operator. Zero syntax errors or parse warnings are tolerated.
2. **Zero-Assumption Testing Invariant**: The agent `MUST NOT` assume or assert that code is valid, ready, or functional without executing either its unit tests (Pester) or an explicit syntax parse first. Relying on visual inspection alone or declaring ready without executing test verification is strictly prohibited.

---

### RULE-PS-022: Prohibition of POSIX/Bash Backslash Escaping in PowerShell
1. **Backslash Literal Character Invariant**:
   In PowerShell language syntax, the backslash (`\`) is strictly a literal character—primarily reserved for filesystem directory separation or inside regular expression strings. It is **never** a language escape character. (PowerShell's language escape character is the backtick `` ` ``, which is separately forbidden per `no-backticks: forbidden`).
2. **Prohibition of POSIX Escaping (`\$`, `\"`, `\n`)**:
   Developers and AI agents `MUST NEVER` use Unix/POSIX-style backslash escaping (`\$`, `\"`, `\n`, `\t`) inside PowerShell double-quoted strings, script blocks, or inline `-Command` parameters to suppress variable interpolation or escape quotes.
   - Using `\$var` causes PowerShell to treat `\` as part of the token, parsing it as a command/executable invocation (e.g. `\.status: The term '\.status' is not recognized as a name of a cmdlet, function, script file, or executable program`).
3. **Mandatory Interpolation Suppression & Quote Boundary Standards**:
   - To prevent outer or intermediate shell variable pre-expansion in inline `pwsh -Command` blocks, enclose the code in **single quotes (`'...'`)** or single-quoted here-strings (`@' ... '@`) per `RULE-PS-016`.
   - To include literal dollar signs or quotes in strings, use single-quoted literals, the format operator (`"{0}" -f '$literal'`), or string concatenation (`'$' + $var`).
4. **Pre-Flight Linter & AST Scan Pattern**:
   Any occurrence of `\$[a-zA-Z0-9_]` or `\$PSItem` or `\$_` in PowerShell scripts or command blocks represents a fatal syntax defect and fails workspace readiness gates.

---

### RULE-PS-023: Left-Side Null Equality Comparison Invariant
In PowerShell equality comparisons (`-eq`, `-ne`), `$null` `MUST ALWAYS` be positioned on the **left side** of the operator.
1. **Rationale & Array Filtering Behavior**:
   In PowerShell, when the left operand of an equality operator is an array or collection, the operator acts as a filter returning elements that match, rather than evaluating to a scalar boolean. When `$null` is placed on the right (e.g. `$items -eq $null`), an array containing null elements yields an array of `$null`s (which evaluates to truthy), leading to subtle logical bugs. Placing `$null` on the left (`$null -eq $items`) guarantees an unambiguous scalar boolean comparison regardless of the right-hand operand type.
2. **PSScriptAnalyzer Alignment**:
   This invariant enforces complete compliance with PSScriptAnalyzer rule `PSPossibleIncorrectComparisonWithNull` (`$null should be on the left side of equality comparisons`).
3. **Mandatory Syntax Standard**:
   - **Correct**:
     ```powershell
     if ($null -ne $parent) { ... }
     while ($null -eq $response) { ... }
     ```
   - **Forbidden**:
     ```powershell
     if ($parent -ne $null) { ... }   # Violates RULE-PS-023 / PSPossibleIncorrectComparisonWithNull
     while ($response -eq $null) { ... }
     ```

---

### RULE-PS-024: Prohibition of Implicit Confirmation & SupportsShouldProcess Over-Engineering
1. **Bare CmdletBinding Standard**:
   Custom workspace tools, cmdlets, and scripts `MUST NOT` declare `SupportsShouldProcess = $true` or specify `ConfirmImpact` attributes in their `[CmdletBinding()]` declarations. Scripts `MUST` use standard, bare `[CmdletBinding()]`.
2. **Rationale**:
   PowerShell's `SupportsShouldProcess` framework introduces implicit, out-of-band runtime confirmation prompts (especially when the host session's `$ConfirmPreference` is `High`). This causes unattended scripts and automated agent tools to stall waiting for interactive console input, obscures control flow, and creates contradictory execution behavior between interactive and non-interactive sessions.
3. **Explicit In-Code Confirmation Invariant**:
   If an operation genuinely requires operator confirmation (such as destructive disk operations, irreversible volume alterations, or data pruning), that confirmation `MUST` be implemented explicitly in the script's code flow (e.g., via `Read-Host`, explicit prompt logic, or dedicated `-Force` switch parameters), where all prompts, user choices, and outcomes are visibly logged and exceptions are caught via `try { ... } catch { ... }`.
4. **Opportunistic Remediation on Acceptance**:
   Whenever any existing script is edited, refactored, or reviewed under a proposal, any lingering `SupportsShouldProcess` or `ConfirmImpact` declarations `MUST` be removed as part of the standard pre-acceptance quality check.

---

### RULE-PS-025: Model-Atom-Controller (MAC) Modular Implementation Invariant
1. **Architectural Triad Separation**:
   PowerShell tool suites and command workflows across the workspace `MUST` adhere to the Model-Atom-Controller (MAC) architectural pattern:
   - **Model (`*State.psm1`, `*Data.psm1`)**: Encapsulates state persistence, data contracts, and schema invariants (e.g. SQLite DB access, JSON ledgers). Models execute zero UI rendering and zero workflow orchestration.
   - **Atom (`*Atoms.psm1`, `LCM_Shared/`)**: Reusable, single-purpose, highly cohesive functions that perform isolated operations (e.g. string formatting, AST parsing, token extraction, single system queries). Atoms must be pure or idempotent, stateless, and independently unit-testable.
   - **Controller / Dispatcher (`Invoke-*.ps1`, `Show-*.ps1`)**: Orchestrates atoms, evaluates flow switches, and coordinates execution flow between models, views, and external daemons. Controllers contain workflow logic but must not re-implement low-level atom routines.
2. **Code Segment Bounding**:
   Individual functions and atom bodies `MUST NOT` exceed bounded cognitive complexity. Monolithic script files exceeding 500 lines `MUST` externalize discrete functional blocks into cohesive modular atoms.
3. **Mandatory Pester Unit Test Coverage**:
   Every newly created or refactored Atom module `MUST` be accompanied by a dedicated Pester v5 unit test suite (`tests/*Atoms.Tests.ps1`) verifying both nominal execution and error boundary conditions.





