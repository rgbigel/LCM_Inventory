---
CRP-ID: CRP-263
column_name: details
title: "LCM Inbox Two-Phase Acknowledgement"
---
Urgent: implement a two-phase acknowledgement protocol for the LCM inbox return channel. Phase 1 records immediate receipt acknowledgement when an inbox item is accepted for processing. Phase 2 publishes a terminal success or failure outcome only after processing completes. Senders must receive a deterministic outcome when processing fails, blocks, or classifies an item unexpectedly.
