---
CRP-ID: CRP-382
column_name: details
title: "Live Data For Standard Displays From SQLite Views"
---
Operator 2026-11-20 (live test, B11): data changes must not require rendering, only a refresh. Today the renderers read the JSON stores and bake the data into multi-MB HTML artifacts, re-rendered on every open (CRP-335). Target: static page templates rendered only on format change; pages fetch their data from daemon data routes answered from SQLite views; refresh = reload data. Linked to CRP-358.
