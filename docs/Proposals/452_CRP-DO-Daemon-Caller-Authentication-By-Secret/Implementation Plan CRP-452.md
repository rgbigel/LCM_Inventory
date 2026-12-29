# Implementation Plan: CRP-452 - DO Daemon Caller Authentication By Secret

Date: 2026-12-29 17:51:46

- src/do/auth.go: refuse every state-changing request without the key; LCM_DO_REQUIRE_KEY removed.
- Callers send the key through LcmDoClient.psm1 (build_do.py takes it before it replaces the binary).
- Listener check of do.exe and LcmDoClient.psm1 accepts the device path of a mounted image.
