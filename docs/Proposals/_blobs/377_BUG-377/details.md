---
CRP-ID: BUG-377
column_name: details
title: "Python Byte-Code Caches Left In Governed Repositories"
---
The Claude line-ending hook (importing Repair-LcmLineEndings.py by file path) and the py_compile gate write __pycache__ folders into governed repositories (LCM_AI/.claude/hooks, LCM_Tools/tools), which are not git-ignored there. Fix: no byte-code writing by the hook and the gate (sys.dont_write_bytecode / python -B), and __pycache__/ ignored in every LCM repository.
