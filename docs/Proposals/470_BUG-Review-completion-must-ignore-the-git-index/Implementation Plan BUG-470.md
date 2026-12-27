# Implementation Plan: BUG-470 - Review completion must ignore the git index

Date: 2026-12-27 17:12:27

- `tools/Submit-ReviewResult.ps1`: `git reset -q` before the commit path set; the former index-leftover handling
  is replaced by it.
