# Change Request Portal: Submitter's guide

This guide is for **anyone who submits a change request (CR)**: technicians, engineers, and anyone submitting for someone else. It walks you step by step through raising a request in the Change Request Portal and following it until it closes.

It follows the **Change Enablement SOP** (sections 3.3, 4, 5 and 6, and checklist C.1) and the portal as built.

> **The pictures are drawings of the portal's screens, not screenshots.** Names, numbers and dates in them are examples. Pink numbered circles match the numbered steps in the text.

## Contents

1. [Before you start](#1-before-you-start)
2. [Pick the right change type](#2-pick-the-right-change-type)
3. [Open the portal](#3-open-the-portal)
4. [Check the schedule for your dates](#4-check-the-schedule-for-your-dates)
5. [Submit your request, step by step](#5-submit-your-request-step-by-step)
6. [If Submit is blocked](#6-if-submit-is-blocked)
7. [After you submit](#7-after-you-submit)
8. [Your request screen](#8-your-request-screen)
9. [When your request comes back to you](#9-when-your-request-comes-back-to-you)
10. [Approved: implementing the change](#10-approved-implementing-the-change)
11. [Emails you'll get](#11-emails-youll-get)
12. [Checklist and quick answers](#12-checklist-and-quick-answers)

---

## 1. Before you start

### Do you need a change request?

You need a CR for anything that **changes the network, the infrastructure, or an established baseline** (SOP 1.3 and 4.5):

| Use | For | Where |
|---|---|---|
| **Change Request** (this guide) | Adding, changing or removing a service, system, network device, operating system, application or portal site. HW or SW that isn't on the baseline. New projects on the network. Changes to operational drawings | **Change Request Portal** |
| **IT Request (ITR)** | Single-user requests for things already approved: installing baseline software, a new monitor, licence transfers | **IT Request Portal**. CM moves it to a CR if it turns out to be new or above baseline |
| **ITRC / ITWG** | Major new capabilities and requirements from outside the A6 environment | ITRC/ITWG process. The A6 baseline changes that result are then submitted as CRs |

Not sure? Ask the **Change Enablement (CM) team** before you start.

### Have these ready

| You need | Notes |
|---|---|
| **What, who, why** | A clear title, a description of the work, who and what is affected, and why it's needed |
| **Where** | Base and building, and the systems the change touches |
| **When** | A planned start and end, and whether there'll be an outage and for how long |
| **Software details** *(Software changes)* | Software name, current version and new version |
| **Hardware details** *(Hardware changes)* | Make, model and serial numbers, plus new serial numbers if items are being replaced |
| **A completed Rollback Plan** | **Required.** Download the blank template from the portal (step 1 below), fill it in, and save it with **"Rollback"** in the file name |
| **Supporting files** | Test results, drawings, vendor notes, anything the boards will want to see |

> **Describe your testing and security work** in the description or an attachment: what was tested, and which STIGs, SRGs or vendor hardening guides apply. The TRB checks both (SOP checklist C.1).

---

## 2. Pick the right change type

The change type decides **which boards review your request**, so pick it carefully.

| Type | Use it when | Examples | Reviewed by |
|---|---|---|---|
| **Standard** | Routine, low-risk work that matches a **pre-approved Standard change model** | Monthly vendor patches · IAVA/IAVM fixes · minor version upgrades of baseline software | Nobody. It goes straight to Implementation |
| **Normal** | Most changes: anything unique, or with higher risk or mission impact | New server build or decommission · new web app release · adding or removing baseline software or network equipment | TRB, then CAB, then Change Authority |
| **Emergency** | Delay would **cause or prolong an outage**, or a drop in service | Restoring a failed service · stopping an outage · replacing faulty equipment that's causing an outage | Emergency CAB (ECAB) |

These are the routes each type takes through the portal:

![The route for each change type](docs/user-guides/img/11-routes.png)

- **Standard** only if your change matches an approved Standard change model in the CM Master Documents Repository. **Name the model** in the description. If there's no model yet, submit it as **Normal** and ask in the description for it to become a Standard model.
- **Emergency** only if it meets the criteria above. **Submit the CR, then call or message the CM team straight away.** If the ECAB decides it isn't an emergency, it's sent back to you and changed to Normal.
- **Normal changes take time:** the TRB, the CAB and the Change Authority each meet on their own schedule. Submit well before your planned start.

---

## 3. Open the portal

- From the **Change Management SharePoint page**, where the portal is embedded, or
- from the **app link** or **Teams tab**, or
- from the link in any portal **email**, which opens that request directly.

**The first time,** you're asked to **Allow** the SharePoint and Office 365 Users connections. Click **Allow**. It only happens once.

The portal opens on the **board**. You only see **your own requests** and requests that someone submitted **for you**.

![The board](docs/user-guides/img/01-board.png)

| # | Control | What it does |
|---|---|---|
| 1 | **Search** | Finds your requests by the start of the **title** or **CR number** |
| 2 | **Category · Type filters** | Show only Hardware, Software or Network, or only one change type |
| 3 | **⟳ Refresh** | Reloads the board. It also refreshes itself every minute |
| 4 | **Schedule** | Opens the calendar of planned changes (section 4) |
| 5 | **+ Request a New Change** | Opens the New Request screen (section 5) |

Each column is a **stage**, and each card is a request. The coloured stripe on the left of a card is its priority: red Critical, orange High, gold Moderate, grey Low. **Click a card** to open it.

> If the portal looks out of date after an update, close it completely and open it again.

---

## 4. Check the schedule for your dates

Before you choose your dates, check that nothing else is planned at the same place or for the same program (SOP 3.3 and 5.6).

1. On the board, click **Schedule**.

![The Forward Schedule of Change](docs/user-guides/img/12-schedule.png)

2. Use **‹ ›** to find your month (**1**). **Today** jumps back to this month.
3. Look at the days you want. Each chip is a planned change, showing its **CR number and A6 program**. Its colour is the request's stage. Hover over a chip to see its title.
4. A **red outline** (**2**) is a possible clash: another change at the **same location** or for the **same A6 program**, at overlapping times.
5. **Click a day** to list its changes on the right (**3**), with times, location, stage, and outage and clash warnings.
6. Click **← Board** to go back.

If there's a clash, pick other dates, or talk to the other change's requester and explain in your description why both can go ahead. The CM team checks the schedule again before your request moves on, and the CAB discusses clashes.

---

## 5. Submit your request, step by step

On the board, click **+ Request a New Change**. The New Request screen opens.

Fields with a red **\*** are required. Some fields only appear for some categories, so fill in the form from top to bottom.

![The New Request screen, top half](docs/user-guides/img/02-new-top.png)

**Step 1 — Get the Rollback Plan template.** Click **Download Rollback Plan template** (**1**). Fill the PDF in and save it on your computer with "Rollback" in the file name. You'll attach it in step 15. *Skip this if you already have a completed plan.*

**Step 2 — A6 program** (**2**). Pick the program the change affects. If it isn't in the list, pick **Other** and type the program name in the box that appears underneath:

![Other program, and submitting for someone else](docs/user-guides/img/05-other-program.png)

**Step 3 — Requested by** (**3**). This starts as **you**. If you're submitting for someone else, click ✕ to clear yourself, then type part of their **name or email** and pick them from the list. **Requester email** fills in by itself, and can't be typed over.

**Step 4 — DSN** (**4**). The requester's DSN.

**Step 5 — Title** (**5**). A short description people will recognise on the board, e.g. *Upgrade VDI client to Horizon 2406*.

**Step 6 — Category** (**6**). **Hardware**, **Software** or **Network**. This decides which detail fields appear in step 12, and which managers are told about the request.

**Step 7 — Change type ⓘ** (**7**). **Standard**, **Normal** or **Emergency** (section 2). Hover over the label or the drop-down to see what each one means. The line under the box repeats it for the type you picked.

![Change type help](docs/user-guides/img/05b-change-type-help.png)

**Step 8 — Priority, Risk and Impact** (**8**).

| Field | Choices | Means |
|---|---|---|
| **Priority** | 1 - Critical · 2 - High · 3 - Moderate · 4 - Low | How soon it needs handling |
| **Risk** | 1 - Critical · 2 - High · 3 - Moderate | How likely the change is to fail or cause side effects, and how bad that would be |
| **Impact** | 1 - Critical · 2 - High · 3 - Moderate | How many users, services and missions are affected by the change or an outage |

**Step 9 — Planned start and end** (**9**). Pick the date, hour and minute for each. The end can't be before the start. *These are optional to submit, but **your change only appears on the Schedule if they're set**, and the CM team will ask for them.*

**Step 10 — Outage expected?** (**10**). Switch to **Yes** if users will lose a service. **Outage duration** then becomes required, e.g. *2 hours*.

**Step 11 — Location** (**11**). Base and building, e.g. *Ramstein AB, Bldg 2105*.

**Step 12 — Software or hardware details** (**12**). These appear once you've picked a category:

| Category | Fields |
|---|---|
| **Software** | Software name · Current version · New version *(if applicable)* |
| **Hardware** | Make · Model · Serial number(s) · New serial number(s) *(if items are replaced)* |
| **Network** | None. Describe it in **Affected systems** instead |

For Hardware, put **one serial number per line**:

![Hardware details](docs/user-guides/img/04-hardware.png)

> If you change the category after typing details, the other category's details are not saved. Check them again.

Scroll down for the rest of the form.

![The New Request screen, bottom half](docs/user-guides/img/03-new-bottom.png)

**Step 13 — Affected systems** (**13**). The systems the change touches, e.g. *VDI connection servers, Exchange*. **Required for Network changes.**

**Step 14 — Description, Impact details and Justification** (**14**).

- **Description** *(required)*: what you'll do and how. Include your testing and the STIG/SRG work. For a Standard change, name the Standard change model.
- **Impact details**: who and what is affected, and how.
- **Justification**: why the change is needed, e.g. end of support, a security fix, a mission need.

**Step 15 — Attachments** (**15**). Click **Attach file** and add your **completed Rollback Plan**. **You can't submit without at least one attachment.** Add any supporting files too (up to 10). Files upload when you submit.

**Step 16 — Submit request** (**16**). Click **Submit request** at the top right. The portal checks the form, saves it, gives it a CR number and takes you back to the board.

![Submitted](docs/user-guides/img/07-submitted.png)

You'll see **Change request CR-2026-0NN submitted**, and your card appears in **1. Requested**. Write down the CR number: it's how everyone will refer to your change.

**CR numbers** look like **CR-2026-015**: the year, then a count that restarts at 001 every 1 January.

> **← Board** leaves without saving. Nothing is kept until you click **Submit request**.

---

## 6. If Submit is blocked

If something is missing, a red bar appears at the top and nothing is saved. Fix what it says and click **Submit request** again.

![An error when submitting](docs/user-guides/img/06-error.png)

| Message | What to do |
|---|---|
| *Choose an A6 Program.* | Pick a program in step 2 |
| *Type the A6 program name.* | You picked **Other**: type the program name in the box under it |
| *Choose who is requesting this change.* | Pick a person in **Requested by** (step 3) |
| *Attach the completed Rollback Plan PDF.* | Attach your Rollback Plan (step 15) |
| *Planned end can't be before planned start.* | Fix the dates (step 9) |
| *Fill in every field marked with a red star.* | A required field is empty. Look for a red **\***, including the software or hardware fields and Outage duration |
| *Couldn't submit: …* | Something went wrong while saving. Check your connection and try again. If it keeps happening, send the CM team the message |

---

## 7. After you submit

- The **History** on your request starts with *Created: Submitted in the app by …* (and *on behalf of …* if you submitted for someone else).
- The **CM team** gets an email about your new request. The **SW managers** (Software) or **HW managers** (Hardware) get one too.
- **You and the person you submitted for** both see the request on your boards, and both get the emails about it.

**What happens next:** the CM team checks that your request is complete, that the change type is right, that the Rollback Plan is attached and filled in, and that the dates don't clash (SOP 6.3). Then they move it on:

| Type | Next stage | What you do |
|---|---|---|
| **Normal** | **Technical Review Board**, then **CAB**, then **Change Authority** | Answer questions, and present the change at a board meeting if you're asked |
| **Emergency** | **Emergency CAB**, convened straight away | Stay reachable. The CM team keeps in touch until it's done |
| **Standard** | **Implementation** | Make the change in your planned window (section 10) |

**The CM team handles everything after you submit.** The TRB, CAB, ECAB and Change Authority meet and decide, and the CM team records each board's decision and notes in the portal and moves your request on. Nobody from the boards works in the portal, so **the CM team is your contact** for any question about your request. You can always see where it is on the board, or on its progress tracker.

---

## 8. Your request screen

Click your card on the board to open the request.

![Your request in Requested](docs/user-guides/img/08-detail-requested.png)

| # | Part | What it's for |
|---|---|---|
| 1 | **Save changes** | Saves your edits without moving the request |
| 2 | **Progress tracker** | The stages on your request's route. **Green** = done, **coloured** = where it is now, **grey** = still to come |
| 3 | **The form** | Your request's details and attachments |
| 4 | **Notes** | Description, then one tab for each stage's notes as it gets there. The bold tab is the one you can edit |
| 5 | **History** | Every move, decision and comment, newest first, with who and when |
| 6 | **Add comment** | Type in the box, then click **Add comment** to add a note to the History |

### While it's in Requested, you can change it
While your request is in **1. Requested**, you can edit any detail, the **Description** and the attachments:

1. Make your changes.
2. Click **Save changes**.

Each change you save is listed in the History. The CM team may also correct small things, such as the category or priority, and that's logged in the History too.

### After it leaves Requested, it's read-only
Once it has moved on, the details show as plain text and can't be changed. You can still:

- **read** every board's notes on their tabs, and follow the **History**,
- **add attachments**, at every stage except Close,
- **add comments**.

![A request at the CAB](docs/user-guides/img/10-detail-cab.png)

> **Need to change the scope, systems or dates after it's left Requested?** Approval covers only what's in the CR. Add a comment explaining the change **and contact the CM team**, who will send the request back so it can be reviewed again (SOP 1.4).

> **Comments don't send emails.** If someone needs to act on your comment, contact them directly as well.

---

## 9. When your request comes back to you

### Needs changes (from the TRB)
If the TRB wants something changed before it approves a Normal request, the CM team sends it back to you with **Needs changes**. You'll get an email (*CR-… needs changes before TRB review*):

![The needs-changes email](docs/user-guides/img/13-email.png)

1. Click the link in the email to open the request. It's back in **1. Requested**.
2. Read what needs to change. It's on the **TRB** tab (**1**) and at the top of the **History** (**2**), starting *NEEDS CHANGES:*.

![A request sent back with Needs changes](docs/user-guides/img/09-needs-changes.png)

3. **Fix the request** (**3**): edit the details, update the Description, or attach a new version of the Rollback Plan.
4. Click **Save changes** (**4**).
5. Type a short note saying what you changed, and click **Add comment** (**5**).
6. **Tell the CM team it's ready.** Comments don't send emails. The CM team checks it and moves it to the TRB again.

### Sent back
The CM team may send a request back a stage, for example when information is missing or the scope changed. If it comes back to **Requested**, you'll get *CR-… was sent back to you*, and the reason is in the email and the History. Fix it as above.

### Rejected
If a board rejects a change, the CM team records it and the request closes. You get *CR-… was rejected*. The board's reason is on that board's notes tab, starting *REJECTED:*.

A rejected request can't be reopened. If the change is still needed, fix what the board raised and **submit a new request**, which starts from the beginning (SOP 6.10).

### Deferred or held
If the CAB defers your request, or the Change Authority holds it, the decision stays **Pending** and the CM team writes the reason in that board's notes. It's usually taken up at the next meeting.

---

## 10. Approved: implementing the change

When your request reaches **Implementation**, you get *CR-… is approved for implementation*. Requesters are often the people doing the work. If that's you (SOP 3.7 and 6.7):

![Implementation](docs/user-guides/img/14-implementation.png)

1. Make the change **in the approved window**, following the approved plan and DISA STIGs, SRGs and vendor hardening guidance.
2. Set the **Assignee(s)** (**1**), everyone doing the work, and the **Actual start** and **Actual end**.
3. If the **software version or serial numbers** you installed differ from the request, correct them.
4. Open the **Implement** tab (**2**) and write **implementation notes**: what was done and any issues.
5. Click **Save changes**.
6. When the work is finished, click **✔ Completed** (**3**). It needs implementation notes.

**✔ Completed** shows *✔ Complete* on your card, tells the CM team, and asks the HW or SW managers to update the CMDB. The CM team then moves it on: to **PIR** (Normal and Emergency) or straight to **Close** (Standard).

> **If the change fails,** run your Rollback Plan, write down what happened in the implementation notes, and tell the CM team straight away.

### PIR and Close

- At **PIR**, the CM team confirms with you that the change worked and records the outcome: *Successful*, *Successful with issues*, *Failed* or *Rolled back*. Emergency changes always get a formal PIR, so expect to be asked for details.
- At **Close**, you get *CR-… is closed*. The request is now read-only, and a permanent record with all its attachments is filed in the Change Archive.

---

## 11. Emails you'll get

Emails arrive about 1 to 5 minutes after the action. Each has a link that opens the request. They go to **both** the person in *Requested by* and the person who submitted it.

| When | Subject starts with | What to do |
|---|---|---|
| Sent back to Requested | *CR-… was sent back to you* | Read the reason, fix it, tell the CM team (section 9) |
| TRB asks for changes | *CR-… needs changes before TRB review* | Read the TRB notes, fix it, tell the CM team (section 9) |
| Approved by all its boards | *CR-… is approved for implementation* | Implement in the approved window (section 10) |
| Closed | *CR-… is closed* | Nothing |
| Rejected | *CR-… was rejected* | Read the reason. Submit a new request if it's still needed |

You won't get an email when you submit, when someone comments, or when your request moves between boards. Check the board for those.

---

## 12. Checklist and quick answers

### Before you click Submit (SOP checklist C.1)

- [ ] The change type matches the change (Standard only if an approved model applies)
- [ ] Title, description, impact details and justification are complete
- [ ] Location and affected systems are entered
- [ ] Software or hardware details are entered for the category
- [ ] Planned start and end are set, and checked against the Schedule
- [ ] Outage expected is set, with the duration if Yes
- [ ] The completed Rollback Plan is attached
- [ ] Testing and security (STIG/SRG) work is described

### Quick answers

| Question | Answer |
|---|---|
| I can't see my request on the board | Click **⟳ Refresh**. Clear the search box and set both filters back to *All*. You only see requests you submitted or that were submitted for you |
| I submitted for someone else. Who gets the emails? | Both of you, and both of you see it on your boards |
| Can I edit my request? | Yes, while it's in **Requested**. After that, add a comment and contact the CM team |
| Can I add a file later? | Yes, at any stage except Close. Click **Save changes** afterwards |
| Can I delete or withdraw my request? | Not yourself. Add a comment saying why, and contact the CM team |
| My change is urgent | If it meets the Emergency criteria (section 2), submit it as **Emergency** and contact the CM team straight away |
| Can I move my request to the next stage? | No. Only the CM team moves requests, once each board has decided |
| Who records the board decisions? | The CM team, after each board meeting. Board members don't use the portal |
| Who do I contact? | The Change Enablement (CM) team, through the Change Management SharePoint page |

> **Don't edit requests directly in the SharePoint list.** Always use the portal. Editing the list skips the History and the emails (SOP 11.1).
