# Walkthrough: BUG-455 - Completion fails when the origin repository has only excluded changes

Date: 2026-12-26 21:14:01

- Cause: the origin repository (CRP-434) was tested with `git status --porcelain`, which also lists excluded files; the submit step then found nothing to commit and refused (CRP-442).
- Fix: committable paths decide, as for the governed repositories. Regression test added.
