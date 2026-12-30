# Walkthrough: CRP-486

Date: 2026-12-30 09:03:12

- Module and 9 Pester cases; installer exception in RULE-PS-011 with rationale; LCM_Shared Implementation and Requirements.
- Real call from a non-elevated, unattended shell: daemon asked, script not listed, nothing run, exit 1.
- Not tried: the UAC prompt itself and a daemon run of a listed installer.
