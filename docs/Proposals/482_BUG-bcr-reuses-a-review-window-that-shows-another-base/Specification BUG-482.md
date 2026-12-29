---
CRP-ID: BUG-482
Title:
```yaml
CRP-ID: BUG-482
Title: BUG: bcr reuses a review window that shows another baseline
Scope: bug
Baseline-Version: 10.8
Author: rgbig, Claude
Date: 2026-12-29 17:35:06
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

 bcr reuses a review window that shows another baseline
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: rgbig, Claude
Date: 2026-12-29 17:35:22
Status: In Progress
Plan-State: in_progress
Progress-State: in_progress
Priority: 6
App-ID: None
---

# Specification: BUG-482

Operator 2026-12-29: the review window opened for CRP-481 compared F: although bcr reported G:. Cause: the window was reused on the drive in BCR own record, not on the folders it shows.
