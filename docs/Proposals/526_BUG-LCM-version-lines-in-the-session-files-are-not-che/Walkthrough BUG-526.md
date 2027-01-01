# Walkthrough: BUG-526 - BUG: LCM version lines in the session files are not checked against version.json

Date: 2027-01-01 08:36:37

- New `tools/lcm_version_lines.py`, called by `Invoke-LCM_GoodNight.ps1`; the stale `$scriptVersion` 10.8.5 of that
  script is aligned to 11.0.1.
- `tests/test_lcm_version_lines.py`: 3 tests. PowerShell parser on GoodNight: 0 errors.
- Live run on the session files: 4 stale lines reported, then corrected from 10.8 to 11.0.
- Not tested: a real GoodNight run with the new step.

## Closing

### Result

1. Met: the four lines state 11.0.
2. Met by code and parse; not run inside a real GoodNight.
3. Met (unit test).

Open points: first real GoodNight run with the step.

### Completion record
Completed: 2027-01-01 08:39:06  
Accepted by: rgbig  
Commits: LCM_AI 98ed264, LCM_Inventory ca081bdd
