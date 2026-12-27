---
CRP-ID: BUG-466
column_name: details
title: "Hub state restore test fails: document is not defined"
---
tests/ControlHubLaunchFilters.test.cjs, test 'Hub publication and presentation restore retain repo, review mode, state/event and selection': LcmDisplayRestoreState uses document, the test context has none (ReferenceError at line 102), so the restore comparison never runs. Fails the same way with the committed Hub template. No readiness gate runs this test file. Registered and fix ordered by operator 2026-12-27.
