# Walkthrough: CRP-544 - Document preview: sidebar hidden and window width 80 percent

Date: 2027-01-01 20:41:32

## Path and evidence
- VS Code has no setting for either value: `tools/Set-PreviewWindowState.py` presets them in the preview's own data folder.
- A new window of a running instance opened at full width until `window.newWindowDimensions: inherit` was added.
- The first running check looked at window titles and saw the operator's previews; it now reads the instance lock file.
- `test_set_preview_window_state.py`: 3 passed. Live, throwaway profile: first and second window 1920 px wide against
  2385 px before (80 %), sidebar hidden (window captures).
- Documentation: SystemConfiguration Requirements and Implementation.

## Closing
### Result
Sidebar hidden and width 80 % on newly opened preview windows: met in a throwaway profile.
Open points: on the operator's profile the width applies once all preview windows have been closed; not tried there.
The "open the git repository?" notice seen in the test windows is unchanged behaviour.

### Completion record
Completed: 2027-01-01 20:51:08  
Accepted by: rgbig  
Commits: LCM_Inventory f581efa0
