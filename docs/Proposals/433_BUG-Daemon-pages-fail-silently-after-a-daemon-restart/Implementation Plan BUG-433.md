# Implementation Plan: BUG-433 - Daemon pages fail silently after a daemon restart (stale key, false help success)

Date: 2026-12-22 13:53:32

| File | Change |
|:--|:--|
| `src/do/auth.go` 10.2.5 | `keyShimScript`: key renewal after 401 (read own page, new key, one repeat); `injectKeyScript` uses it |
| `src/do/auth_test.go` | `TestKeyShimRenewsAfter401` |
| `src/do/daemon.go` 10.2.21 | version |
| `assets/lcm-tool-explorer.js` 10.8.3 | Help checks the DO answer |
| `DoT/do.exe` | rebuilt and redeployed |
| `docs/Implementation.md` 10.8.24 | 3.19.6 key shim renewal, 3.19.7 Help |
