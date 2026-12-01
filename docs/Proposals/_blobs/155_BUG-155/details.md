---
CRP-ID: BUG-155
column_name: details
title: "LCM Tool Explorer Tool Name and Run Action Column Interaction Correction"
---
Corrected inverted interaction switch between Tool Name column and Actions & Modes column in LCM Tool Explorer: clicking Tool Name link directly executes the command (or opens parameter modal only if mandatory parameters are unfilled), clicking the >Run button in Actions column always opens the Parameter Configuration modal, and removes the redundant 'Run with Parameters...' item from the action dropdown menu.
