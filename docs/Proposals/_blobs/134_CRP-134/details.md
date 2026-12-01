---
CRP-ID: CRP-134
column_name: details
title: "De-Parameterize BeyondComparePath in Invoke-BeyondCompareReview and Standardize Environment Constant"
---
De-parameterize BeyondComparePath from Invoke-BeyondCompareReview.ps1 CLI parameters. In LCM, the Beyond Compare executable path is an immutable environment setting / documentation standard, making runtime parameter prompting unnecessary and noisy.
