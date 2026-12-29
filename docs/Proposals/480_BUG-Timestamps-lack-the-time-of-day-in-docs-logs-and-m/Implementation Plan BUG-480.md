# Implementation Plan: BUG-480 - Timestamps lack the time of day

Date: 2026-12-29 16:58:14

- Scripted rewrite of date-only values in documentation and in code header lines of every repository; data, logs, scratch, archive, evolution history, generated rule exports and code literals are left out.
- Date writers in the tools changed to 'yyyy-MM-dd HH:mm:ss'; date keys used for comparison or file names stay.
- One ledger row (proposal_dates) filled with 00:00:00.
