# Walkthrough: CRP-411 - Data Design Display Per Subsystem

Date: 2026-12-15 17:53:40

## Path Taken

- First build: Claude decided both open questions itself (documents only; anchors). Operator answered them on
  2026-12-26: live schema of the subsystem databases as well; one display with a subsystem parameter. Rebuilt so.
- Back of a section is its own "Back to the group" link; the registry Back of the page is the LCM_Inventory group.
- Reopened 2026-12-26: schema tree along foreign keys; nine tools.db tables rebuilt with their foreign keys (trial on
  a copy first: rows, indexes, counters unchanged); table `schema_descriptions` filled from the data design
  documents; home numbers changed to <group>-<position> with "Data design" as <group>-0 (operator 2026-12-26 00:00:00). supervision.db and proposals.db already had their relations.
