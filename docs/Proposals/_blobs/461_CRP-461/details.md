---
CRP-ID: CRP-461
column_name: details
title: "BCR baseline commands: one operation each, backup file date, stale unpinned baseline replaced"
---
Operator 2026-12-27: (1) The baseline date comes only from the Macrium backup file; never mix it with the last log entry inside the image (changes RULE-REV-012 baseline identity). (2) A stale baseline that is unpinned is ELIGIBLE for unmount; the next bcr mounts the latest baseline in its place (changes "tools never dismount", RULE-REV-012; the change check of RULE-REV-013 stays to be decided). (3) Commands that each do exactly one operation: unpin (no mount, no window), unmount <drive>, refresh <drive>. Observed: bcr -Unpin cleared an empty pin, then mounted the newest image on G: and opened a window while F: stayed mounted.
