# App updates

**No updates waiting to be built.**

The last set (Parts 1–7) was built on 4 Dec 2026:
1. hover help for change types
2. "Other" A6 program
3. several assignees
4. the Emergency CAB route
5. a History line for every field change
6. software and hardware details with the CMDB tasker
7. CAB and Authority approvers

They still need folding into the [build guide](Change-Request-PowerApp-Guide.md) and the [CM user guide](User-Guide-Change-Manager.md). Until then, their full steps are in git history: `git show bb12b98:DetailScreen-Fixes.md`. One change came after that version: in 7b, each approver card goes straight after its decision (ECABDecision · CABDecision · CABApprover · AuthorityDecision · AuthorityApprover) and is two columns wide (WidthFit on, dragged to the form's right edge), so each decision and its approver fill a row.

The CM-3 Change Request form is its own update, in [CR-Form/](CR-Form/README.md).

The Scope table, which replaces Part 6's software and hardware fields, is its own update too: [Scope-Table-Updates.md](Scope-Table-Updates.md).

New updates go here as Parts.
