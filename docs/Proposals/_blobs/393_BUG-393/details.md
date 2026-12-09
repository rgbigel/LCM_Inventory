---
CRP-ID: BUG-393
column_name: details
title: "Open Items Left Behind In Completed Bundles"
---
Operator 2026-12-01: CRP-386 was pushed while its Walkthrough still said "Not done: a display page (option B) can follow after the CRP-382 data service"; nothing carried it on. Open items must be passed on: a completion must never leave an open item only in a closed bundle. Fix: sweep existing bundles and carry every open item into a live CRP; completion gate (verified / COMPLETE) refuses while a bundle names an open item without a carry-over pointer.
