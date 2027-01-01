# Walkthrough: CRP-533 - Set-LcmWindowZone --activate brings the placed window to the front

Date: 2027-01-01 13:03:03

- `--activate` added; asks the daemon's `/foreground` with the daemon key.
- Tests: test_set_lcm_window_zone 6 run, OK (1 skipped).
- Live: with VS Code in front, `--title Unbenannt --zone right --activate` left Notepad in front. A first run with
  `--process notepad.exe` placed one of two Notepad windows while the other stayed in front.

## Closing

### Result

Met: without `--activate` unchanged; with it the placed window came to the front in the live test; a failure is said.
Open points: when `--process` matches several windows the first one is taken, as before.

### Completion record
Completed: 2027-01-01 13:06:25  
Accepted by: rgbig  
Commits: LCM_Inventory 634017ee
