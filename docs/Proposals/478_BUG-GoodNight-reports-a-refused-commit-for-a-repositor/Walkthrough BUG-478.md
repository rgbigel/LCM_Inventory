# Walkthrough: BUG-478 - BUG: GoodNight reports a refused commit for a repository with nothing to stage

Date: 2026-12-29 12:37:05

- 2026-12-29: PowerShell parser 0 errors. Reproduced in a scratch repository with a nested repository: dirty child only, nothing staged (skipped); after the child commit the root has the new reference to commit.
- Not tested: a live GoodNight run.
- Root entry removed: no nested-repository entry left in the root index, `SystemConfiguration` is ignored, its repository is still there.
