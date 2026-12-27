---
CRP-ID: BUG-471
column_name: details
title: "A second review cohort cannot be created: state inactive is refused by the database"
---
Found by CRP-423: Set-LcmReviewCohort create sets state inactive when a cohort is open; review_cohorts.state allows open, held, closed. Status Control previews the same state. Requirements also say reopening closes the open cohort; the code refuses instead.
