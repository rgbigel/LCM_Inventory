---
CRP-ID: BUG-433
column_name: bcr_disposition_notes
title: "BUG: Daemon pages fail silently after a daemon restart (stale key, false help success)"
---
BUG-433: daemon pages keep working after a daemon restart. auth.go 10.2.5 (DO daemon 10.2.21): the page key shim (keyShimScript) renews its key once when a same-origin request gets 401 (reads its own page, takes the new key, repeats the request once; foreign pages still cannot read the key). Tool Explorer 10.8.3: Help reports success only on an accepted DO answer; header feature list corrected (Rename, Archive, Delete, Cleanup not implemented in the DO daemon, bulk edits staged). Implementation 10.8.24: 3.19.6 key shim renewal, 3.19.7 Help. Operator tested and accepted 2026-12-22 (complete 433).
