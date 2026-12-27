# Implementation Plan: CRP-431 - Retire the PowerShell daemon and the retired dispatch scripts

Date: 2026-12-22 13:44:24

- Remove modules/LcmDaemon and the tests of its classes and the preload of them in two check tools.
- Rename src/do/legacy_routes(_test).go to page_routes(_test).go. The scripts themselves were removed by CRP-458.
