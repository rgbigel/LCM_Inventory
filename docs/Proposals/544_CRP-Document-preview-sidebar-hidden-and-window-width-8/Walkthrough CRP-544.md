# Walkthrough: CRP-544 - Document preview: sidebar hidden and window width 80 percent

Date: 2027-01-01 20:41:32

## Path and evidence
- VS Code has no setting for either value: `tools/Set-PreviewWindowState.py` presets them in the preview's own data folder.
- A new window of a running instance opened at full width until `window.newWindowDimensions: inherit` was added.
- The first running check looked at window titles and saw the operator's previews; it now reads the instance lock file.
- `test_set_preview_window_state.py`: 3 passed. Live, throwaway profile: first and second window 1920 px wide against
  2385 px before (80 %), sidebar hidden (window captures).
- Documentation: SystemConfiguration Requirements and Implementation.

## Reinstated 2027-01-01
- Operator: a newly opened window was full width while two preview windows were open (the instance copies the active
  window's size). The opener now narrows such a window after it opened.
- Tests: 4 passed. Live, throwaway profile: with the first window widened to 2385 px, the second opened and ended at
  1892 px.

## Closing
### Result
Newly opened preview windows are narrow with and without a running instance: met in a throwaway profile.
Open points: none

### Completion record
Completed: 2027-01-01 21:32:57  
Accepted by: rgbig  
Commits: LCM_Inventory e43e5861
