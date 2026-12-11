# Change Request Portal (Power Apps)

A Microsoft 365 change-request portal. Requests are submitted in a Power Apps app and tracked on a board through up to seven stages:

1. Requested
2. Technical Review Board (TRB), for Normal changes only
3. Change Advisory Board
4. Change Authority
5. Implementation
6. PIR (post-implementation review)
7. Close

Standard changes go straight from Requested to Implementation, then Close. Emergency changes skip the TRB.

## Contents

| File | Purpose |
|---|---|
| [Change-Request-PowerApp-Guide.md](Change-Request-PowerApp-Guide.md) | Step-by-step build of the whole app: SharePoint lists, board, New Request screen, detail screen, stage rules and routes, publishing, email flows, tests and troubleshooting |
| [Change-Request-Form-Setup.md](Change-Request-Form-Setup.md) | *Retired.* The Microsoft Form and flow used before requests were submitted in the app |
| [Provision-ChangeRequestLists.ps1](Provision-ChangeRequestLists.ps1) | Creates the SharePoint lists and uploads the rollback template (PnP.PowerShell) |
| [Rollback-Plan-Template.pdf](Rollback-Plan-Template.pdf) | Fillable Rollback Plan form that requesters attach to every change |
| [Build-RollbackPdf.ps1](Build-RollbackPdf.ps1) | Regenerates the Rollback Plan PDF: `./Build-RollbackPdf.ps1 -OutFile .\Rollback-Plan-Template.pdf` |
| [Migration-Guide.md](Migration-Guide.md) | Step-by-step move from the test SharePoint site to production: lists, template, app copy, permissions, testing, go-live, and the email flows and roles to build afterwards |
| [DetailScreen-Fixes.md](DetailScreen-Fixes.md) | App updates not yet in the build guide. Parts 1–7 are built and waiting to be folded in (see the file for where their steps are) |
| [Change-Archive-Guide.md](Change-Archive-Guide.md) | Archive flow: when a change closes, a PDF of the whole record plus its attachments is filed in a SharePoint library by program, year, month and CR |
| [Archive-Flow-Fixes.md](Archive-Flow-Fixes.md) | Checklist of fixes for the original archive flow, found while testing the manual copy |
| [Scope-Table-Updates.md](Scope-Table-Updates.md) | Replaces the software and hardware fields with a Scope table of any number of configuration items, for the CM-3 form's section 4, the CMDB tasker and the archive |
| [CMDB-Tasker-Flow-Guide.md](CMDB-Tasker-Flow-Guide.md) | Separate flow that emails the HW or SW managers to update the CMDB when a change is completed (update Part 6g) |
| [CR-Form/](CR-Form/README.md) | The CM-3 Change Request form, filled in and attached when the Change Authority (or ECAB) approves, without Premium: portal changes, the flow, the Office Script and the template tools |
| [Forward-Schedule-of-Change.md](Forward-Schedule-of-Change.md) | Step-by-step build of the Schedule screen: a month calendar of planned changes with clash warnings and a day panel |
| [User-Guide-Change-Manager.md](User-Guide-Change-Manager.md) | Step-by-step guide for the CM team, with pictures of each screen: the board, the request screen, every stage of Normal, Emergency and Standard changes (approvers, CMDB check, PIR), send-backs, emails, the Schedule, the archive and the daily routine. Also as [PDF](User-Guide-Change-Manager.pdf) |
| [User-Guide-Submitter.md](User-Guide-Submitter.md) | Step-by-step guide for people submitting change requests, with pictures of each screen: choosing the type, the New Request form, fixing submit errors, Needs changes, implementing and emails. Also as [PDF](User-Guide-Submitter.pdf) |
| [SharePoint-Intro.md](SharePoint-Intro.md) | Intro text for the Change Management SharePoint page: how to submit a request, the routes for each change type, and the schedule |
| [hardware-cmdb](https://github.com/hinsonha0116/hardware-cmdb) (separate repository) | Plan for moving the hardware CMDB from the Excel/Power Query/macro workbook to Dataverse: tables, Dataflow, cleanup, app, flows, reports, cutover and timeline |
| [TODO.md](TODO.md) | Everything left to implement, in order: test-site build, migration, and production follow-ups |
| [Troubleshooting-Notes.md](Troubleshooting-Notes.md) | Resolved notes from the New Request screen work. Explains why the choice fields use classic Drop downs |
| [docs/](docs/) | Screen layout diagrams used in the build guide, and `Build-Mockups.ps1`, which regenerates them. `docs/user-guides/` holds the user guides' pictures and `build.py`, which redraws them and rebuilds both guide PDFs |

## Setup order

1. Run `Provision-ChangeRequestLists.ps1` against your SharePoint site, or create the lists by hand (build guide, Step 1).
2. Build the app and the email flows by following `Change-Request-PowerApp-Guide.md`, including the Schedule screen from `Forward-Schedule-of-Change.md`.
3. To move from a test site to production, follow `Migration-Guide.md`.
