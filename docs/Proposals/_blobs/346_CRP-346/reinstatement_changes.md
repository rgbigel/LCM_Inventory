---
CRP-ID: CRP-346
column_name: reinstatement_changes
title: "BCR Window Ownership And Tab Refresh Instead Of Relaunch"
---
Found 2026-11-18 21:26: the review window record never matches, because ConvertFrom-Json turns StartTime into a DateTime and [string] cuts it to seconds; reuse only worked through the "one window with active _LCM tab" fallback, so a Text Compare tab in front caused a second BC window. Compare start times as instants.
