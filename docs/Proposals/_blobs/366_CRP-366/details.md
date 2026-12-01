---
CRP-ID: CRP-366
column_name: details
title: "Central Interpreter Registry In Tools Database"
---
Operator 2026-11-19 option B: interpreter paths recorded once in tools.db (table runtimes: python = D:\Tools\Python314\python.exe, python-venv = workspace .venv); trampolines get the absolute path baked in by the catalog generator; PowerShell consumers resolve it through one atom; no bare python/py/python3/pyw; Claude ad-hoc: <runtimes.python> -I script.py, no inline -c. Rule RULE-PY-010.
