---
CRP-ID: BUG-286
column_name: details
title: "[BUG] Control Hub daemon outage capture and automatic recovery"
---
When the Control Hub daemon listener on port 9876 is unavailable, the condition must be durably recorded and a bounded automatic recovery attempt must be made before the Hub falls back to cached/local data. The operator must see the recovery outcome. This BUG also corrects the daemon status diagnostic failure when the legacy Run-key value is absent.
