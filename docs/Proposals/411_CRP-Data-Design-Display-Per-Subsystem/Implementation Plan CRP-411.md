# Implementation Plan: CRP-411 - Data Design Display Per Subsystem

Date: 2026-12-15 17:53:40

New `tools/Show-DataDesign.py` (live schema of `*/data/**/*.db`, read-only, and `DataDesign*.md`; parameter `?subsystem=`); registry seed row `data_design` (lcm_display_registry.py); the "Data design" row of Show-Home.py links to it; `tests/test_show_data_design.py`; documentation.
