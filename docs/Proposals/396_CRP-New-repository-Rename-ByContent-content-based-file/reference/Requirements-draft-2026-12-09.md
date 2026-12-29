# Rename_ByContent - Operator Requirements Draft (verbatim)

Module: docs/Proposals/396_CRP-New-repository-Rename-ByContent-content-based-file/reference/Requirements-draft-2026-12-09.md  
Purpose: Verbatim operator first design of Rename_ByContent (chat, 2026-12-09 00:00:00); source for the CRP-396 Specification and the future Rename_ByContent/docs/Requirements.md.  
Path: LCM_Inventory/docs/Proposals/396_CRP-New-repository-Rename-ByContent-content-based-file/reference/Requirements-draft-2026-12-09.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Reference (operator input, unchanged below the line)  
Date: 2026-12-09 20:24:06

---

# Rename_ByContent

## Purpose

Rename files based on information extracted from their content and optionally from parts of the original filename.

The solution must be configuration-driven through a JSON file and must not require code changes when a new document type, bank, account, or naming scheme is added.

The primary use case is account statements and financial documents, but the implementation must be generic enough for any text-based content source.

---

# Repository

```text
Rename_ByContent
├─ Docs
│  └─ Requirements
│     └─ Rename_ByContent.md
├─ Source
│  └─ Rename_ByContent.ps1
└─ Tests
```

---

# Primary Configuration

```text
D:\OneDrive\Documents\Briefe\Auszüge\NamePatterns.json
```

Default root:

```text
D:\OneDrive\Documents\Briefe\Auszüge
```

---

# Supported File Types

The solution shall support:

```text
.pdf
.txt
.md
.csv
.log
```

---

# Content Reading

## PDF

PDF files shall be converted to text using:

```text
D:\Tools\Beyond Compare 5\PdfToText.exe
```

Default parameter:

```powershell
-PdfToTextPath "D:\Tools\Beyond Compare 5\PdfToText.exe"
```

## Text Files

The following file types shall be read directly:

```text
.txt
.md
.csv
.log
```

using:

```powershell
Get-Content -Raw
```

---

# PowerShell Compatibility

Must support:

```text
Windows PowerShell 5.1
PowerShell 7+
```

---

# Configuration File

```json
{
  "Profiles": [
    {
      "Name": "HanseaticBank",
      "Enabled": true,

      "Path": "HanseaticBank",

      "AccountName": "Visa",

      "FileNameRegex": ".*\\.pdf$",

      "ContentExtract": {
        "Statement": "Ihr\\s+Kontoauszug\\s+Nr\\.\\s*(\\d+)\\s*/\\s*20\\d{2}",
        "Year": "Ihr\\s+Kontoauszug\\s+Nr\\.\\s*\\d+\\s*/\\s*(20\\d{2})"
      },

      "TargetPattern": "{Year}-{Statement:00} {Account}",

      "SkipOKNames": true
    },

    {
      "Name": "BankPSD",
      "Enabled": true,

      "Path": "BankPSD",

      "AccountName": "PSD",

      "FileNameRegex": ".*\\.pdf$",

      "ContentExtract": {
        "Statement": "Kontoauszug\\s*:\\s*Nr\\.\\s*(\\d+)\\s*/\\s*20\\d{2}",
        "Year": "Kontoauszug\\s*:\\s*Nr\\.\\s*\\d+\\s*/\\s*(20\\d{2})"
      },

      "NameExtract": {
        "AccountId": "^([0-9]{6,})_"
      },

      "TargetPattern": "{Year}-{Statement:00} {Account} {AccountId}",

      "SkipOKNames": true
    }
  ]
}
```

---

# Profile Processing

If no profile is specified:

Process all profiles where:

```json
"Enabled": true
```

If a profile is specified:

```powershell
-Profile HanseaticBank
```

Only that profile shall be processed.

---

# Parameters

```powershell
-RootPath
-Profile
-PdfToTextPath
-Recurse
-WhatIf
```

Defaults:

```powershell
RootPath =
"D:\OneDrive\Documents\Briefe\Auszüge"

PdfToTextPath =
"D:\Tools\Beyond Compare 5\PdfToText.exe"
```

---

# File Discovery

Files shall be selected using:

```json
"FileNameRegex"
```

Example:

```json
".*\\.pdf$"
```

Example:

```json
".*Auszug.*\\.pdf$"
```

The implementation shall use regular expressions.

DOS wildcards are not required.

---

# ContentExtract

ContentExtract defines values that shall be extracted from file content.

Example:

```json
"ContentExtract": {
    "Statement": "...",
    "Year": "..."
}
```

All extraction patterns use a regular expression.

The first capture group becomes the value.

Example:

```regex
Kontoauszug\s*:\s*Nr\.\s*(\d+)\s*/\s*20\d{2}
```

returns:

```text
Statement=1
```

---

# NameExtract

NameExtract extracts values from the filename.

Example:

```json
"NameExtract": {
    "AccountId": "^([0-9]{6,})_"
}
```

Filename:

```text
5512345678_MeinKonto.pdf
```

Result:

```text
AccountId=5512345678
```

The first capture group becomes the value.

---

# Available Tokens

The following tokens are always supported:

```text
{Year}
{Statement}
{Statement:00}
{Account}
```

Additionally:

Every NameExtract key becomes a token.

Example:

```json
"NameExtract": {
    "AccountId": "^([0-9]{6,})_"
}
```

creates:

```text
{AccountId}
```

---

# TargetPattern

Defines the final filename without extension.

Example:

```json
"{Year}-{Statement:00} {Account}"
```

Result:

```text
2024-03 Visa.pdf
```

Example:

```json
"{Year}-{Statement:00} {Account} {AccountId}"
```

Result:

```text
2024-03 PSD 5512345678.pdf
```

---

# Statement Formatting

Special token:

```text
{Statement:00}
```

shall format:

```text
1  -> 01
2  -> 02
9  -> 09
10 -> 10
11 -> 11
```

---

# Missing Tokens

If a token cannot be resolved:

Example:

```text
{AccountId}
```

but no AccountId exists.

The token shall be replaced by:

```text
empty string
```

No exception shall be thrown.

---

# Invalid Filename Characters

Invalid filename characters shall be replaced:

```text
<
>
:
"
/
\
|
?
*
```

with:

```text
_
```

---

# SkipOKNames

Example:

```json
"SkipOKNames": true
```

If enabled:

Files already matching the target naming convention shall not be opened.

They shall be skipped immediately.

Valid examples:

```text
2024-01 Visa.pdf
2024-02 Visa.pdf
2024-03 Visa-01.pdf
2024-03 Visa-02.pdf
```

This optimization exists to avoid unnecessary PDF extraction.

---

# Name Conflict Handling

If the target filename already exists:

Append:

```text
-01
-02
-03
...
```

Example:

```text
2024-03 Visa.pdf
```

already exists.

New result:

```text
2024-03 Visa-01.pdf
```

Next:

```text
2024-03 Visa-02.pdf
```

and so on.

---

# Recursion

If:

```powershell
-Recurse
```

is specified:

Process all matching files in subdirectories.

Otherwise:

Process only the profile directory.

---

# Error Handling

Errors in one file must not stop processing.

Continue with the next file.

Errors shall be logged.

Examples:

```text
Unable to open file
Pattern not found
PDF extraction failed
Configuration error
```

---

# Logging

Minimal console output.

Examples:

```text
Processing profile: HanseaticBank

Renamed:
OldFile.pdf
 ->
2024-03 Visa.pdf

Skipped:
2024-02 Visa.pdf

Warning:
Statement not found

Error:
PDF extraction failed
```

---

# PowerShell Requirements

Implementation must comply with repository PowerShell rules.

Important:

```text
ASCII only
No BOM
No Unicode punctuation
```

Use:

```powershell
Set-StrictMode -Version Latest
```

Must support:

```powershell
SupportsShouldProcess
```

and:

```powershell
-WhatIf
```

---

# Future Extension Goals

The design shall allow future additions without script modifications.

Examples:

- additional banks
- additional account types
- statement variants
- non-bank documents
- additional tokens
- additional file readers

New document types should normally only require modifications to:

```text
NamePatterns.json
```

without changes to source code.
