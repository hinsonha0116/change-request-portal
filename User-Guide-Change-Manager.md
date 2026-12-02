# Change Request Portal: Change Manager's guide

This guide is for the **Change Enablement (CM) team**. It walks through the portal as the CM team sees it, then takes you step by step through a change, from the moment it's submitted to the moment it's closed and archived.

> **Only two kinds of people use the portal: the CM team, and submitters / implementers.** The TRB, CAB, ECAB and Change Authority still meet and decide, but nobody from those boards works in the portal. **The CM team records every board's decision, checklist, notes and approver**, and clicks **Needs changes**, **Reject** and **Move** for them.

It follows the **Change Enablement SOP** and the portal as built, including the updates in [DetailScreen-Fixes.md](DetailScreen-Fixes.md): the Emergency CAB, software and hardware details, the CMDB tasker and *CMDB updated* check, several assignees, a History line for every field change, and the CAB and Authority approvers. Submitters have their own guide: [User-Guide-Submitter.md](User-Guide-Submitter.md).

> **The pictures are drawings of the portal's screens, not screenshots.** Names, numbers and dates in them are examples. Pink numbered circles match the numbered steps in the text.

## Contents

1. [The portal at a glance](#1-the-portal-at-a-glance)
2. [Opening the portal](#2-opening-the-portal)
3. [The board](#3-the-board)
4. [The request screen](#4-the-request-screen)
5. [Submitting for someone else](#5-submitting-for-someone-else)
6. [A Normal change, step by step](#6-a-normal-change-step-by-step)
7. [Emergency changes](#7-emergency-changes)
8. [Standard changes](#8-standard-changes)
9. [Sending back, rejecting and commenting](#9-sending-back-rejecting-and-commenting)
10. [Emails](#10-emails)
11. [The Schedule](#11-the-schedule)
12. [The change archive](#12-the-change-archive)
13. [Your daily routine and looking after the portal](#13-your-daily-routine-and-looking-after-the-portal)
14. [Quick reference](#14-quick-reference)

---

## 1. The portal at a glance

Every change to A6 systems is raised as a **change request (CR)** and moves through review stages until it's closed. The portal keeps the request, every decision, the notes from each stage, the attachments and a full history in one place.

### The stages

| Stage | What happens | Must be true before it moves on |
|---|---|---|
| **Requested** | The requester submits. You check it's complete | — |
| **Technical Review Board (TRB)** *(Normal)* | The TRB checks the technical plan, testing and Rollback Plan. You record its decision | TRB decision = **Approved** |
| **Emergency CAB (ECAB)** *(Emergency)* | The ECAB decides quickly on an urgent change. You record its decision | ECAB decision = **Approved**, ECAB approver picked |
| **Change Advisory Board (CAB)** *(Normal)* | The CAB reviews risk, impact, security and timing. You record its decision | CAB decision = **Approved**, CAB approver picked |
| **Change Authority** *(Normal)* | The Change Authority gives final approval. You record its decision | Authority decision = **Approved**, Authority approver picked |
| **Implementation** | The implementer makes the change and clicks **✔ Completed** | Implementation notes filled in, **CMDB updated** = Yes |
| **PIR** (Post Implementation Review) *(Normal and Emergency)* | You confirm the change worked | PIR outcome chosen |
| **Close** | Done, or rejected. The record is archived | — |

### The route depends on the change type

![The route for each change type](docs/user-guides/img/11-routes.png)

| Change type | Route |
|---|---|
| **Normal** | Requested → TRB → CAB → Change Authority → Implementation → PIR → Close |
| **Emergency** | Requested → ECAB → Implementation → PIR → Close |
| **Standard** | Requested → Implementation → Close |
| *Informational (older requests only)* | Requested → CAB → Change Authority → Implementation → PIR → Close |

The portal knows each route. **Move** always goes to the next stage on that request's route, and the progress tracker only shows the stages it will pass through.

### Who does what

| Role | Can |
|---|---|
| **CM team (you)** | See every request · edit any request while in *Requested* · record the **TRB, ECAB, CAB and Authority decisions**, the TRB checklist, each board's notes and the **approvers** · **Needs changes** · **Reject** · **Move** requests forward · **Send back** · set **CMDB updated** · record the PIR outcome |
| **HW and SW managers** | See every request · get the new-request emails and the CMDB tasker · set **CMDB updated** during Implementation |
| **Implementer / assignee** | Fill in implementation details · correct software versions or serial numbers · **✔ Completed** |
| **Requesters** (everyone else) | Submit requests · see only their own, or ones submitted for them · edit them while in *Requested* · **Add comment** |

**Only the CM team records decisions and moves requests between stages.** After each board meeting, you set the decision, write the notes, pick the approver and click **Move**, all in one go, because Move saves first.

---

## 2. Opening the portal

- **From the Change Management SharePoint page:** the portal is embedded on the page.
- **From the app link** or the team's **Teams tab**, if one has been added.
- **From an email:** every notification email has a link that opens that request directly.

**The first time** you open it, you're asked to **Allow** the SharePoint and Office 365 Users connections. That's normal, and it only happens once.

If the app ever looks out of date after an update, close it completely and open it again (sometimes twice).

---

## 3. The board

The board is the home screen. It has one column per stage, and each change request is a card in its stage's column.

![The board, as the CM team sees it](docs/user-guides/img/cm-01-board.png)

| # | Control | What it does |
|---|---|---|
| 1 | **Search** | Finds requests whose **title** or **CR number** starts with what you type. Typing `CR-2026-01` finds CR-2026-010 to 019 |
| 2 | **Category · Type filters** | All categories · Hardware · Software · Network, and All types · Standard · Normal · Emergency |
| 3 | **All requests / My requests** | You see everyone's requests. Switch to *My requests* to see only the ones you submitted or that were submitted for you. Requesters don't get this switch: they only ever see their own |
| 4 | **⟳ Refresh** | Reloads the board now. It also refreshes itself every minute |
| 5 | **Schedule** | Opens the calendar of planned changes (section 11) |
| 6 | **+ Request a New Change** | Opens the New Request screen (section 5) |
| 7 | **The ECAB column** | Appears only while an Emergency change is at the ECAB, then disappears once it moves on. The other columns renumber themselves |
| 8 | **✔ Complete** | The implementer has clicked Completed. The request is waiting for **you** to check it and move it on |

The number in each column header, e.g. **4. CAB (1)**, is how many cards are in that column with the current search and filters.

**Reading a card:**

```
┃ CR-2026-015                           ← CR number (✔ Complete once the implementer has finished)
┃ Upgrade VDI client to Horizon 2406    ← title
┃ Moderate · Software · Normal          ← priority · category · change type
┃ Risk Moderate · Impact High
┃ Keegan Bowman · VDI · 01 Dec 2026     ← requester · A6 program · submitted
```

- **The coloured stripe** on the left is the priority: red = Critical, orange = High, gold = Moderate, grey = Low.
- **Each column is sorted** by last changed, newest at the top.
- **Click a card** to open the request.

> The board only hides other people's requests inside the app. Anyone with access to the SharePoint site could still open the list directly.

---

## 4. The request screen

Click any card to open its request. This is a Normal request in *Requested*, as the CM team sees it:

![The request screen in Requested](docs/user-guides/img/cm-02-requested.png)

| # | Part | What it's for |
|---|---|---|
| 1 | **The form** | The request's fields. Fields appear as the request reaches their stage, and can only be edited at their own stage |
| 2 | **Save changes** | Saves your edits without moving the request. **← Board** (or **← Schedule**) goes back |
| 3 | **Notes** | Description, TRB, ECAB, CAB, Authority, Implement and PIR tabs. A tab appears once the request reaches that stage. Only the current stage's note is editable, and that tab is **bold**. You write every board's notes |
| 4 | **History** | Every event, newest first, with who and when. *✎ Changes* lines show each field that was changed on save, with the old and new values |
| 5 | **Move to … →** | Saves, checks the stage's rule, and moves to the next stage on the route |

Above the form, the **progress tracker** shows the stages on this request's route: **green** = done, **coloured** = where it is now, **grey** = still to come.

### Who can edit what

| Fields | Editable when | By |
|---|---|---|
| The request details (program, title, category, type, priority, risk, impact, dates, outage, location, affected systems, description) | in *Requested* | anyone who can open it, including you |
| Software name and versions, or make, model and serial numbers | in *Requested*, and again in *Implementation* | anyone (the implementer corrects them to what was installed) |
| TRB decision and checklist (rollback plan reviewed, tested, security / STIG reviewed), TRB notes | at the TRB | **CM team** |
| ECAB decision and notes | at the ECAB | **CM team** |
| CAB decision and notes | at the CAB | **CM team** |
| Authority decision and notes | at the Change Authority | **CM team** |
| **CAB / ECAB approver**, **Authority approver** | at that stage | **CM team** |
| Assignee(s) · Actual start / end | in Implementation | anyone |
| **CMDB updated** | in Implementation | CM team, HW and SW managers |
| PIR outcome | at PIR | anyone (you record it) |
| Attachments | at every stage except Close | anyone |

Read-only fields show as plain text. Empty optional fields are hidden once the request has left *Requested*. A comment you type but don't post is cleared when you leave the screen.

### The action bar

| Button | Who sees it | What it does |
|---|---|---|
| **← Send back** | CM, at any stage except Requested and Close | Returns the request to the previous stage on its route. **A comment is required** |
| **Reject** | CM, at the TRB, ECAB, CAB or Change Authority | Closes the request as *Rejected*, when the board rejects it. **A comment is required** |
| **✔ Completed** | Anyone, in Implementation (until clicked) | Marks the work done, emails the CM team and sends the CMDB tasker. Needs implementation notes |
| **Needs changes** | CM, at the TRB | Sends the request back to the requester, when the TRB asks for changes. **A comment is required** |
| **Add comment** | Everyone | Adds the comment to the History without moving the request. No email |
| *comment box* | Everyone | The comment that goes with the next action |
| **Move to … →** | CM, at any stage except Close | Saves, checks the stage's rule, and moves to the next stage on the route |

**Every button saves first.** You never lose an edit by clicking Move.

---

## 5. Submitting for someone else

Anyone can submit a request, including you on someone else's behalf. The steps are the same as in the [submitter's guide](User-Guide-Submitter.md#5-submit-your-request-step-by-step), section 5.

![The New Request screen](docs/user-guides/img/02-new-top.png)

1. On the board, click **+ Request a New Change**.
2. In **Requested by** (**3**), click ✕ to clear yourself, then type part of the person's **name or email** and pick them. **Requester email** fills in by itself.
3. Fill in the rest of the form, attach the completed **Rollback Plan**, and click **Submit request**.

The History starts with *Created: Submitted in the app by you on behalf of …*. Both of you see the request on your boards, and both get the requester emails.

**CR numbers** look like **CR-2026-015**. The middle part is the year, and the count restarts at 001 every 1 January. Requests from before this numbering keep their old number, e.g. CR-00012.

---

## 6. A Normal change, step by step

### Stage 1 — Requested: check it and move it on

You'll get the *New change request* email, or you'll see the card in **1. Requested**.

**Step 1 — Open the request and check it** (SOP checklist C.2):

- the details are complete and make sense,
- the **change type** is right, because it decides the route. A **Standard** request must match an approved Standard change model. An **Emergency** request must meet the Emergency criteria (delay would cause or prolong an outage or a drop in service),
- **category, priority, risk and impact** are sensible,
- the **software or hardware details** are filled in for the category,
- the **Rollback Plan** is attached and filled in,
- the **planned dates** are set, and the **Schedule** shows no unresolved clash (section 11).

**Step 2 — Fix small things yourself** (**1**). While the request is in *Requested*, you can edit any field and the Description. Click **Save changes** (**2**). Each change you make shows in the History (**4**) as *✎ Changes (Requested)*, e.g. *Priority: 3 - Moderate → 2 - High*.

**Step 3 — For anything bigger, ask the requester.** Type your question and click **Add comment**, and contact them directly, since comments don't send emails. Requesters can edit their own request while it's in *Requested*.

**Step 4 — Move it on.** Type a short comment if you like and click **Move to Technical Review Board →** (**5**). Put it on the next TRB's agenda.

> The TRB decision is reset to *Pending* every time a request moves into the TRB.

### Stage 2 — TRB

The TRB reviews the change at its meeting. **You record the outcome in the portal.**

![A request at the TRB](docs/user-guides/img/cm-03-trb.png)

After the meeting:

1. Set the **TRB decision** and tick the **checklist** items the TRB confirmed (**1**). None of the checklist items are required.
2. Write the **TRB notes** on the **TRB** tab (**2**): what the TRB reviewed and said.
3. Then, depending on the TRB's decision:

| TRB decision | You click | What happens next |
|---|---|---|
| **Approved** | **Move to Change Advisory Board →** (**6**) | It moves to the CAB. Move saves the decision and notes first |
| **Rejected** | **Reject** (**3**), with the reason in the comment box | The request closes as *Rejected* (section 9) |
| **Needs changes** | **Needs changes** (**4**), with what needs to change in the comment box | It goes straight back to **Requested**. The TRB notes get a *NEEDS CHANGES: …* line, and the requester gets an email. Once it's fixed, you move it to the TRB again |

**← Send back** (**5**) returns it to *Requested* without a TRB decision, e.g. when information is missing (section 9).

If you click **Move** before the decision is *Approved*, you'll see *The TRB decision must be Approved before this change can move on*.

### Stage 3 — CAB

Put the request on the next CAB agenda, published at least two working days before the meeting.

![A request at the CAB](docs/user-guides/img/cm-04-cab.png)

After the meeting:

1. Set the **CAB decision** (**1**) and write the **CAB notes** on the **CAB** tab.
2. **Pick the CAB approver** (**2**): the person who approved it at the meeting. Type part of their name and pick them.
3. Click **Move to Change Authority →** (**3**). Move saves first, so you can do all three in one go.

If the CAB rejects it, type the reason and click **Reject** instead (section 9).

**If the CAB defers it,** leave the decision at **Pending**, write the reason in the CAB notes and click **Save changes**. It comes back at the next CAB.

**If the approver is missing,** Move stops and tells you:

![Move blocked until the approver is picked](docs/user-guides/img/cm-05-gate.png)

### Stage 4 — Change Authority

Put the request on the next Change Authority agenda. After the meeting:

1. Set the **Authority decision** and write the **Authority notes**.
2. Pick the **Authority approver**, the same way as the CAB approver.
3. Click **Move to Implementation →**. The requester (CC CM) gets *CR-… is approved for implementation*.

If the Change Authority rejects it, click **Reject** with the reason. If it holds it, leave the decision at **Pending**, write the reason in the Authority notes and save.

The approvers stay on the request, read-only, once it has moved on.

### Stage 5 — Implementation

The implementer:

1. sets the **Assignee(s)**, everyone doing the work, and the **Actual start / end**,
2. corrects the **software versions or serial numbers** if they differ from what was installed,
3. writes **Implementation notes**: what was done and any issues,
4. clicks **✔ Completed**. It needs implementation notes.

**✔ Completed** adds *✔ Implementation complete* to the History (**1**), shows **✔ Complete** on the board card, and emails the CM team (*CR-… has been completed by the implementer*). It also sends the **CMDB tasker** to the HW or SW managers:

![A request in Implementation, ready to move to PIR](docs/user-guides/img/cm-08-implementation.png)

![The CMDB tasker email](docs/user-guides/img/cm-09-tasker-email.png)

| Category | Tasker goes to | CC |
|---|---|---|
| Hardware | HW managers | CM team |
| Software | SW managers | CM team |
| Network | HW **and** SW managers | CM team |

The HW or SW manager updates the CMDB, then sets **CMDB updated** to **Yes** (**2**), either on the request or with the **✔ I've updated the CMDB** link in the email. The History records who did it and when.

Then you:

1. check the **Implementation notes** (**3**), the dates and the details,
2. check **CMDB updated** is **Yes**. If it isn't, chase the HW or SW manager, or set it yourself once you've confirmed the CMDB is updated,
3. click **Move to PIR →** (**4**). The CM team gets *CR-… has been implemented and is ready for PIR*.

Move is blocked until both are done: *Add implementation notes before moving on*, or *Confirm the CMDB has been updated (set CMDB updated to Yes) before moving on*.

> You can move a request on without the implementer clicking Completed, as long as there are implementation notes and CMDB updated is Yes. Completed is the implementer's signal to you, and the trigger for the tasker.

### Stage 6 — PIR

![A request at PIR](docs/user-guides/img/cm-10-pir.png)

1. Confirm with the implementer and requester that the change worked.
2. Set the **PIR outcome** (**1**):

   | Outcome | Means |
   |---|---|
   | **Successful** | Met its objectives with no significant issues |
   | **Successful with issues** | Met its objectives, but issues need follow-up |
   | **Failed** | Didn't meet its objectives |
   | **Rolled back** | The Rollback Plan was run and the baseline restored |

3. Write **PIR notes** (**2**): lessons learned and follow-up actions.
4. Click **Move to Close →** (**3**). You'll see *Choose a PIR outcome before closing* if the outcome is empty.

**A formal PIR is required** (SOP 9.3), held within 48 hours of the request reaching PIR, for:

- every **Emergency** change,
- any Normal change that **Failed** or was **Rolled back**,
- any Normal change with **Impact 1 - Critical or 2 - High**,
- any change that caused or contributed to a major incident.

Record the summary, root cause, response and lessons learned in the PIR notes before you close it, and add lessons to the Service Improvement Plan (SIP) where they apply.

### Stage 7 — Close

![A closed request](docs/user-guides/img/cm-11-closed.png)

- The request is now read-only, and **Closed date** is set.
- The requester (CC CM) gets *CR-… is closed*.
- Within a few minutes, the **archive flow** files a PDF record and the attachments in the Change Archive library (section 12). **📁 Open archive** (**1**) appears the next time the request is opened.
- The **History** (**2**) keeps the full record.

---

## 7. Emergency changes

Emergency changes skip the TRB, CAB and Change Authority. The **Emergency CAB** decides instead: **Requested → ECAB → Implementation → PIR → Close**.

![An Emergency change at the ECAB](docs/user-guides/img/cm-07-ecab.png)

1. **The requester submits it as Emergency** and should contact you straight away.
2. **Check it meets the Emergency criteria:** delay would cause or prolong an interruption or drop in service. If it doesn't, change the type to **Normal** while it's in *Requested*.
3. **Click Move to Emergency CAB →.** The progress tracker shows the Emergency route (**1**), and the ECAB column appears on the board.
4. **Convene the ECAB straight away**, in person or virtually: CAB members, the ISSM and the A6 leadership approver for the program.
5. **Record the ECAB decision** (**2**) and write the **ECAB notes**.
6. **Pick the ECAB approver** (**3**).
7. **Click Move to Implementation →** (**4**). Stay in touch with the implementer until it's done. If the ECAB rejects it, click **Reject** with the reason instead.
8. Implementation, the CMDB check and PIR work as for Normal changes. **Every Emergency change gets a formal PIR.**
9. After closing, list it for information on the next Change Authority agenda and minutes.

**If the ECAB decides it isn't an emergency** but it's still needed: **Send back** to *Requested* with a comment, change the type to **Normal**, save, and it follows the Normal route.

---

## 8. Standard changes

Routine, pre-approved changes: **Requested → Implementation → Close**.

- **Check it matches an approved Standard change model** while it's in *Requested*. The requester should name the model in the description. If it doesn't match, change the type to **Normal** before you move it.
- There's no TRB, CAB, Authority or PIR, and their fields and tabs don't appear.
- From *Requested*, **Move** goes straight to **Implementation**.
- Once the implementer has clicked Completed and **CMDB updated** is Yes, **Move** goes straight to **Close**.
- List completed Standard changes for information on the next Change Authority agenda and in the weekly report.

---

## 9. Sending back, rejecting and commenting

### Send back (CM)

![Sending a request back](docs/user-guides/img/cm-06-sendback.png)

1. Type why in the comment box (**1**). **A comment is required.** It goes into the History and the email.
2. Click **← Send back** (**2**). The request returns to the **previous stage on its route**:

| Sent back from | Normal | Emergency | Standard |
|---|---|---|---|
| TRB | Requested | — | — |
| ECAB | — | Requested | — |
| CAB | TRB | — | — |
| Change Authority | CAB | — | — |
| Implementation | Change Authority | ECAB | Requested |
| PIR | Implementation | Implementation | — |

- If it goes back to **Requested**, the requester gets *CR-… was sent back to you*.
- Sending back from Implementation also clears **✔ Complete**, so the implementer can mark it complete again.
- **Send it back when the scope, CIs or schedule change after approval.** Approval covers only what's in the CR, so it has to be reviewed again.

### Reject (when a board rejects it)

- You click **Reject** at the TRB, ECAB, CAB or Change Authority stage, when that board has rejected the change, with a **required comment** giving the board's reason.
- The request goes straight to **Close**, with PIR outcome *Rejected*.
- The comment is added under that board's notes as *REJECTED: …*, without replacing what was there.
- The requester (CC CM) gets *CR-… was rejected*.
- Rejected changes are archived like any other closed change. If the change is still needed, the requester submits a new request.

### Needs changes (when the TRB asks for changes)

- You click it at the TRB to send the request back to **Requested**, with a **required comment** saying what the TRB wants changed.
- Sets the TRB decision to *Needs changes* and adds *NEEDS CHANGES: …* to the TRB notes.
- The requester gets *CR-… needs changes before TRB review*. Once they've fixed it, move it to the TRB again.

### Add comment (everyone)

Adds a note to the History without changing anything else. It doesn't send an email, so contact people directly if they need to act on it.

### Wrong stage or wrong type

- **Wrong stage:** use **Send back** or **Move**, with a comment explaining why. Never change the stage in SharePoint: that skips the History, the rules and the emails.
- **Wrong change type:** correct it while the request is in *Requested*, then save. Its route changes to match.

---

## 10. Emails

All emails come from the flows, about 1 to 5 minutes after the action. Each one has a link that opens the request. Saves and comments don't send emails.

| When | Who gets it | Subject starts with |
|---|---|---|
| A request is submitted | CM team; SW managers (Software) or HW managers (Hardware) | *New change request CR-…* |
| Moved to TRB | CM team | *CR-… is ready for TRB review* |
| Moved to ECAB | CM team, **high importance** | *CR-… needs EMERGENCY CAB review* |
| Moved to CAB | CM team | *CR-… is ready for CAB review* |
| Moved to Change Authority | CM team | *CR-… is awaiting Change Authority approval* |
| Moved to Implementation | Requester, CC CM | *CR-… is approved for implementation* |
| Implementer clicks Completed | CM team | *CR-… has been completed by the implementer* |
| Implementer clicks Completed | HW and/or SW managers, CC CM | *CMDB update required: CR-…* |
| Moved to PIR | CM team | *CR-… has been implemented and is ready for PIR* |
| Sent back to Requested | Requester | *CR-… was sent back to you* |
| TRB clicks Needs changes | Requester | *CR-… needs changes before TRB review* |
| Closed | Requester, CC CM | *CR-… is closed* |
| Rejected | Requester, CC CM | *CR-… was rejected* |

**"Requester"** means both the person in *Requested by* and the person who submitted it.

The four board emails go to the CM team, as a reminder to put the request on that board's agenda. Board members don't get portal emails: send them the agenda and read-ahead material as usual.

---

## 11. The Schedule

Click **Schedule** on the board to open a month calendar of planned changes (the Forward Schedule of Change).

![The Forward Schedule of Change](docs/user-guides/img/12-schedule.png)

- **‹ ›** move between months (**1**), and **Today** jumps back to now.
- Each change shows as a **chip** on every day it runs, with its **CR number and A6 program**. Hover over a chip to see its title. **The chip's colour is the request's stage**, the same colours as the board.
- **A red outline** (**2**) marks a possible clash: another change at the **same location** or for the **same A6 program**, at overlapping times.
- **Click a day** to list its changes on the right (**3**), with times, title, program, location, stage, and outage and clash warnings.
- **Click a change** (a chip or a row in the day list) to open it. **← Schedule** brings you back.

Rejected changes aren't shown. Only requests with a **planned start** appear, so planned dates matter.

**Use it in Requested** to check a new request's dates before you move it on, and **before each CAB** to spot clashes the board should discuss.

---

## 12. The change archive

When a request closes (including rejections), a flow files a permanent record in the **Change Archive** library on the SharePoint site:

```
Change Archive › A6 program › year › month › CR-2026-015 - Title
                                              ├── CR-2026-015 - Change record.pdf
                                              └── every attachment
```

- **The PDF** has every field, grouped by stage, every stage's notes, and the full History at the end. Rejected changes say **Rejected** at the top.
- **Year and month** are the month the change **closed**.
- **📁 Open archive** on a closed request opens the folder. It appears a minute or two after closing, the next time the request is opened.
- **The library is read-only** for most people, so the records can't be changed or deleted by accident.

Changes closed before the archive existed can be archived one at a time: in the **Change Requests** list, select the closed request, then **Automate › Change Request – Archive (run manually)**.

---

## 13. Your daily routine and looking after the portal

### Every working day (SOP 11.6)

| Check | Do |
|---|---|
| **Requested** column | Check new requests and move them on |
| **TRB, CAB and Change Authority** columns | After each meeting, record the decisions, notes and approvers, and move the approved ones on |
| **ECAB** column | Make sure any Emergency change is being acted on |
| **✔ Complete** cards in Implementation | Check the notes and dates, chase **CMDB updated** if it isn't Yes yet, then move on (to PIR, or to Close for Standard) |
| **PIR** column | Record outcomes, hold any required formal PIRs, and close |
| **Waiting requests** | Follow up on anything sitting at a board stage, e.g. not yet on an agenda. Record the follow-up with **Add comment** |

### Meetings and reports (SOP 8.4)

| Product | When |
|---|---|
| CAB and Change Authority **agendas** | At least two working days before the meeting, listing every CR at that stage |
| CAB and Change Authority **minutes** | Within one working day of the meeting, recording each decision |
| **Weekly report** | Change Authority approved changes for the week |

Emergency and Standard changes are listed on the Change Authority agenda and minutes for information.

### People and roles

The people lists are set in the app (**App › Formulas**), and the email recipients are set in the flows.

**Because the CM team records every board's decisions,** the board lists in the app hold the **CM team**, not board members:

| App.Formulas list | Holds |
|---|---|
| `CMTeam` | The CM team |
| `TRBMembers`, `CABMembers`, `ChangeAuthorities` | **The same CM team emails.** This is what lets you edit the TRB, ECAB, CAB and Authority decisions and use Needs changes and Reject |
| `HWManagers`, `SWManagers` | The HW and SW managers |

In the flows, the TRB, CAB and Authority email variables (`TRBEmails`, `CABEmails`, `AuthorityEmails`) also hold the CM team's emails, or the team mailbox.

When someone joins or leaves the CM team:

1. Add or remove their sign-in email, in **lower case**, in `CMTeam`, `TRBMembers`, `CABMembers` and `ChangeAuthorities`, then **Save** and **Publish** the app.
2. Update the matching email variables in the flows.
3. Make sure they have access to the SharePoint site.

### Programs and choices

The A6 program list and the choice lists also live in **App › Formulas**. Changing a choice also means changing the same choice in the SharePoint column. Requesters can pick **Other** and type a program that isn't listed. If a typed program keeps coming up, add it to the list.

### Records

- **Never edit the Change Requests or History lists directly in SharePoint.** It skips the rules, the History and the emails (SOP 11.1).
- **Don't delete requests or History rows,** except test requests made while testing the portal.
- **Changes to the portal itself** (routes, rules, roles, fields, flows) are submitted as CRs, built and tested on the test site first.

### Common questions

| Question | Answer |
|---|---|
| You can't change a TRB, ECAB, CAB or Authority decision, or don't see Reject or Needs changes | Your email must be in `TRBMembers`, `CABMembers` and `ChangeAuthorities` as well as `CMTeam`, exactly matching the account you sign in with (e.g. `@us.af.mil` vs `@af.mil`), in lower case |
| A requester can't see their request | It's matched on the submitter's and the requester's email. Check *Requested by* on the request |
| **Move** says the decision must be Approved | Set the board's decision to *Approved* first. Move saves it for you |
| **Move** asks for an approver | Pick the CAB, ECAB or Authority approver on the form, then click Move again |
| **Move** asks for CMDB updated | The HW or SW manager hasn't confirmed the CMDB update. Chase them, or set it yourself once you've confirmed it |
| **Move** isn't there | You're not in `CMTeam`, or the request is closed |
| An HW or SW manager can't set CMDB updated | Their email isn't in `HWManagers` or `SWManagers` exactly, or the request isn't in Implementation |
| Someone didn't get an email | Check junk mail, then the flow's **Run history** in Power Automate. Emails can take up to 5 minutes |
| The ECAB column doesn't show | It only shows while an Emergency change is at the ECAB. Click **⟳ Refresh** |
| A request is at the wrong stage | Use **Send back** (or Move) with a comment explaining why |
| A request was submitted with the wrong change type | Correct it while it's in *Requested*, then save. Its route changes to match |
| Open archive doesn't show | Wait a few minutes after closing, then reopen the request. If it still doesn't show, check the archive flow's Run history |

For anything else, see the troubleshooting table in the [build guide](Change-Request-PowerApp-Guide.md) (Step 10) and [Troubleshooting-Notes.md](Troubleshooting-Notes.md).

---

## 14. Quick reference

### Your checklist, stage by stage (Normal)

| Stage | You do | Then click |
|---|---|---|
| Requested | Check completeness, change type, details, Rollback Plan, dates and Schedule. Fix or ask | **Move to Technical Review Board →** |
| TRB | After the meeting, set the **TRB decision**, checklist and notes (or click Needs changes / Reject) | **Move to Change Advisory Board →** |
| CAB | After the meeting, set the **CAB decision** and notes, and pick the **CAB approver** | **Move to Change Authority →** |
| Change Authority | After the meeting, set the **Authority decision** and notes, and pick the **Authority approver** | **Move to Implementation →** |
| Implementation | Wait for **✔ Complete**. Check notes, dates and **CMDB updated** | **Move to PIR →** |
| PIR | Confirm the result, hold a formal PIR if required, set the outcome and notes | **Move to Close →** |
| Close | Check the archive was filed | — |

**Emergency:** Requested → **ECAB** (set the **ECAB decision** and notes, pick the **ECAB approver**) → Implementation → PIR (formal PIR) → Close.

**Standard:** Requested → Implementation → Close.

### Messages you might see

| Message | Meaning |
|---|---|
| *The TRB / ECAB / CAB / Change Authority decision must be Approved before this change can move on* | Set the board's decision to *Approved* first |
| *Pick the CAB / ECAB approver before this change can move on* | Pick who approved it at the CAB or ECAB |
| *Pick the Authority approver before this change can move on* | Pick who approved it at the Change Authority |
| *Add implementation notes before moving on* | Implementation notes are empty |
| *Confirm the CMDB has been updated (set CMDB updated to Yes) before moving on* | CMDB updated is still No |
| *Choose a PIR outcome before closing* | The PIR outcome is empty |
| *Add a comment explaining why it's being sent back* | Send back needs a comment |
| *Add a comment explaining the rejection* | Reject needs a comment |
| *Couldn't save: …* | Something in the form stopped the save. Read the rest of the message, or check for a red-starred field |
