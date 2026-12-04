# CMDB tasker flow: a separate Power Automate flow

This flow emails the **HW or SW managers** to update the CMDB when a change has been implemented. It's its own flow, **Change Request – CMDB tasker**, kept apart from the stage-notification emails so it can be built, tested and switched off on its own.

| Category | To | CC |
|---|---|---|
| Hardware | HW managers | CM team |
| Software | SW managers | CM team |
| Network | HW **and** SW managers | CM team |

The managers are the **same people** who get the new-request emails (build guide 8a).

**This guide replaces step 6g** of update Part 6 (now built; its steps are in git history, see [DetailScreen-Fixes.md](DetailScreen-Fixes.md)). Build the tasker here **or** in the stage-notifications flow, not both, or the managers get every tasker twice. If you already added the 6g **Needs CMDB tasker** condition to **Change Request – Stage notifications**, delete it there (and its two manager variables) once this flow works.

**Before you start:** do update Part 6 steps 6a–6f first. This flow reads the new software and hardware columns and the **CMDB updated** field.

**Time:** about 40 minutes.

---

## How it starts

The flow watches the **Change Request History** list, not Change Requests.

When the implementer clicks **✔ Completed**, the app:
1. sets **ImplementationComplete** = Yes on the request, which is a change to an existing item, and
2. **creates** a History row with *To stage* = **Implementation complete**. That's the *"✔ Implementation complete"* line in the request's History.

The new History row is what starts the flow. A trigger condition makes it run **only** for that kind of row, so moves, comments and submissions are ignored.

| Someone… | New History row | This flow |
|---|---|---|
| clicks **✔ Completed** | *Implementation → Implementation complete* | **runs** and sends the tasker |
| moves, sends back or rejects a request | *e.g. CAB → Change Authority* | skipped |
| adds a comment | *same stage in From and To* | skipped |
| submits a request | *From* empty | skipped |

Rejected changes never reach Implementation, so they never get a tasker.

---

## Step 1 — Create the flow and its trigger

1. Go to **make.powerautomate.com** (or your government address), signed in as the account that owns the other change-request flows.
2. Click **+ Create › Automated cloud flow**, name it **Change Request – CMDB tasker**, pick **When an item is created** (SharePoint), and click **Create**.
3. Set **Site Address** to your site and **List Name** to **Change Request History**.
4. **Run only when Completed is clicked.** On the trigger, open **⋯ › Settings**, under **Trigger conditions** click **+ Add**, and paste:
   ```
   @equals(triggerBody()?['ToStage'], 'Implementation complete')
   ```
   Click **Done**.

> **Don't want a second tasker after a send-back?** Send back clears *Completed*, so if a request is sent back to Implementation and completed again, the managers get another tasker. That's useful when what was implemented changed. To send only the first one, add the condition in Step 3, step 2.

---

## Step 2 — The request and the recipients

Add these actions in order. **Rename each one exactly as shown** (**⋯ › Rename**), because later expressions use these names.

| # | Action | Rename to | Settings |
|---|---|---|---|
| 1 | **Compose** | `RequestID` | Inputs: **RequestID** from the trigger's dynamic content |
| 2 | **Get item** (SharePoint) | `Get item` | Site Address: your site · List Name: **Change Requests** · Id: `outputs('RequestID')` *(expression)* |
| 3 | **Initialize variable** | `CMTeamEmails` | Type **String** · Value: the CM team, e.g. `cm.lead@us.af.mil;cm.analyst@us.af.mil` |
| 4 | **Initialize variable** | `HWManagerEmails` | Type **String** · Value: the HW managers, the same addresses as the new-request flow |
| 5 | **Initialize variable** | `SWManagerEmails` | Type **String** · Value: the SW managers, the same addresses as the new-request flow |
| 6 | **Compose** | `CRNumber` | `triggerOutputs()?['body/Title']` *(expression)*: the History row's CR Number |
| 7 | **Compose** | `TaskerEmails` | expression below |

Separate several addresses with **semicolons**. A flow can only read its own variables, so the addresses are typed here as well as in the new-request flow. If your teams have distribution lists, use those, so membership changes don't need flow edits.

**`TaskerEmails`.** Hardware to the HW managers, Software to the SW managers, Network to both:
```
if(equals(body('Get_item')?['Category']?['Value'], 'Hardware'), variables('HWManagerEmails'), if(equals(body('Get_item')?['Category']?['Value'], 'Software'), variables('SWManagerEmails'), concat(variables('HWManagerEmails'), ';', variables('SWManagerEmails'))))
```

---

## Step 3 — Build and send the email

1. **Implementers' names.** Add a **Select** (under *Data Operation*), rename it `Tasker assignees`, and click the **Map** switch so it takes a single text value (*text mode*):
   - **From** *(expression)*, which works with one assignee or several:
     ```
     if(empty(body('Get_item')?['Assignee']), json('[]'), if(startsWith(string(body('Get_item')?['Assignee']), '['), body('Get_item')?['Assignee'], createArray(body('Get_item')?['Assignee'])))
     ```
   - **Map** *(expression)*: `item()?['DisplayName']`

2. **Optional, first tasker only.** To skip the email when CMDB updated is already Yes (e.g. after a send-back), add a **Condition** here with this on the left as an **expression**, **is equal to**, and `true` on the right:
   ```
   equals(body('Get_item')?['CMDBUpdated'], false)
   ```
   Then put actions 3–5 below inside its **True** branch.

3. **The software or hardware details.** Add a **Compose**, rename it `CIDetails`, and paste this as an **expression**. It builds the Software or Hardware rows of the email, with serial numbers one per line, and nothing for Network:
   ```
   if(equals(body('Get_item')?['Category']?['Value'], 'Software'), concat('<tr><td><b>Software</b></td><td>', coalesce(body('Get_item')?['SoftwareName'], '—'), '</td></tr><tr><td><b>Current version</b></td><td>', coalesce(body('Get_item')?['CurrentVersion'], '—'), '</td></tr><tr><td><b>New version</b></td><td>', coalesce(body('Get_item')?['NewVersion'], '—'), '</td></tr>'), if(equals(body('Get_item')?['Category']?['Value'], 'Hardware'), concat('<tr><td><b>Make / model</b></td><td>', coalesce(body('Get_item')?['HardwareMake'], '—'), ' ', coalesce(body('Get_item')?['HardwareModel'], ''), '</td></tr><tr><td valign="top"><b>Serial number(s)</b></td><td>', replace(coalesce(body('Get_item')?['SerialNumbers'], '—'), decodeUriComponent('%0A'), '<br>'), '</td></tr><tr><td valign="top"><b>New serial number(s)</b></td><td>', replace(coalesce(body('Get_item')?['NewSerialNumbers'], '—'), decodeUriComponent('%0A'), '<br>'), '</td></tr>'), ''))
   ```

4. **The email body.** Add a **Compose**, rename it `TaskerBody`, and paste this into **Inputs** as plain text (not as an expression). Replace `YOUR-WEB-LINK` with the app's web link (build guide 8c); if the link has no `?`, use `?crid=` instead of `&crid=`.
   ```html
   <p><b>CMDB update required</b></p>
   <p>Change <b>@{outputs('CRNumber')} – @{body('Get_item')?['Title']}</b> has been implemented. Please update the CMDB to reflect it <b>within 5 working days</b>.</p>
   <table cellpadding="6" style="border-collapse:collapse;font-family:Segoe UI,Arial,sans-serif;font-size:14px">
   <tr><td><b>CR number</b></td><td>@{outputs('CRNumber')}</td></tr>
   <tr><td><b>A6 program</b></td><td>@{body('Get_item')?['A6Program_x002c__x0020_DSN_x002c']}</td></tr>
   <tr><td><b>Category / type</b></td><td>@{body('Get_item')?['Category']?['Value']} / @{body('Get_item')?['ChangeType']?['Value']}</td></tr>
   @{outputs('CIDetails')}
   <tr><td><b>Affected systems</b></td><td>@{body('Get_item')?['AffectedSystems']}</td></tr>
   <tr><td><b>Location</b></td><td>@{body('Get_item')?['Location']}</td></tr>
   <tr><td><b>Implemented by</b></td><td>@{join(body('Tasker_assignees'), ', ')}</td></tr>
   <tr><td><b>Implemented</b></td><td>@{if(empty(body('Get_item')?['ActualStart']), '—', convertFromUtc(body('Get_item')?['ActualStart'], 'W. Europe Standard Time', 'dd MMM yyyy HH:mm'))} → @{if(empty(body('Get_item')?['ActualEnd']), '—', convertFromUtc(body('Get_item')?['ActualEnd'], 'W. Europe Standard Time', 'dd MMM yyyy HH:mm'))}</td></tr>
   <tr><td valign="top"><b>What was done</b></td><td style="white-space:pre-wrap">@{body('Get_item')?['ImplementationNotes']}</td></tr>
   </table>
   <p><b>Please:</b></p>
   <ol>
   <li>Update the configuration items above in the CMDB: add, change or retire records, versions, serial numbers or locations as applicable.</li>
   <li>Open the request and set <b>CMDB updated</b> to <b>Yes</b>, then click <b>Save changes</b>. Add a comment with the CI IDs you changed. The change can't move on until this is done.</li>
   </ol>
   <p>If the change was rolled back, or doesn't match what's in the CMDB, contact the CM team before updating.</p>
   <p><a href="YOUR-WEB-LINK&crid=@{outputs('RequestID')}">Open @{outputs('CRNumber')} in the Change Request Portal</a></p>
   ```
   - **5 working days** is a placeholder. Use the deadline your organization sets.
   - **The A6 program** uses the column's internal name, `A6Program_x002c__x0020_DSN_x002c` ([Troubleshooting-Notes.md](Troubleshooting-Notes.md), Issue 5). On a list built by the provisioning script, it's plain `A6Program`.
   - **Time zone:** `W. Europe Standard Time` is Germany. Use the same one as your other flows.
   - If the `@{...}` parts come through as plain text, rebuild each one by hand from **Expression** or **Dynamic content**.

5. **Send it.** Add **Send an email (V2)** (Office 365 Outlook), rename it `Send CMDB tasker`, and set:

   | Field | Value |
   |---|---|
   | To | `outputs('TaskerEmails')` *(expression)* |
   | Subject | `concat('CMDB update required: ', outputs('CRNumber'), ' – ', body('Get_item')?['Title'])` *(expression)* |
   | Body | **Code view** (`</>`), then insert the **Outputs** of `TaskerBody` |
   | CC *(Show advanced options)* | `variables('CMTeamEmails')` *(expression)* |
   | Importance *(Show advanced options)* | **Enter custom value**: `if(equals(body('Get_item')?['ChangeType']?['Value'], 'Emergency'), 'High', 'Normal')` |

   **To send from the team mailbox** instead, use **Send an email from a shared mailbox (V2)** with **Original Mailbox Address** = the shared mailbox, and the same fields. The flow's owner needs **Send As** on that mailbox (build guide 8d).

6. **Save** the flow and make sure it's **On**.

The finished flow, top to bottom:
> Trigger (History, *To stage = Implementation complete*) → RequestID → Get item → CMTeamEmails → HWManagerEmails → SWManagerEmails → CRNumber → TaskerEmails → Tasker assignees → *(optional condition)* → CIDetails → TaskerBody → Send CMDB tasker

---

## Step 4 — Tidy up the other flow

If **Change Request – Stage notifications** has the **Needs CMDB tasker** condition from update step 6g:
1. Delete that condition (and everything inside it).
2. Delete the `HWManagerEmails` and `SWManagerEmails` variables in that flow, if nothing else there uses them.
3. **Save**.

Leave the **Implementation complete** case in its Switch as it is. That's the separate *"… has been completed by the implementer"* email to the CM team.

---

## Step 5 — One-click "I've updated the CMDB" link (optional)

This adds a second link to the tasker email. When a manager clicks it, the request opens in the app and **CMDB updated** is set to Yes straight away, with a History line saying who confirmed it.

The app's rules still apply. It only ticks the box when **all** of these are true:
- the request is in **Implementation**,
- the person is on the **CM team** or is an **HW or SW manager** (`IsCM` or `IsHWSWManager`, update Part 6b),
- **CMDB updated** isn't already Yes.

Otherwise it says why, and changes nothing. It acts only once per visit, so going back and forth in the app doesn't repeat it.

### 5a. The app: DetailScreen › OnVisible
Open **DetailScreen › OnVisible**. Keep the first line, `Set(varCR, LookUp(…))`, and add this **right after it**, before `Set(varNoteTab, …)`:
```powerfx
If(Param("cmdb") = "done" && !varCMDBLinkDone && varCR.ID = Value(Param("crid")),
    Set(varCMDBLinkDone, true);
    If(
        varCR.Stage.Value <> "Implementation",
            Notify("CMDB updated can only be confirmed while the change is in Implementation.", NotificationType.Warning),
        !(IsCM || IsHWSWManager),
            Notify("Only the CM team or the HW and SW managers can confirm the CMDB update.", NotificationType.Warning),
        varCR.CMDBUpdated,
            Notify("CMDB updated was already set to Yes.", NotificationType.Information),
        Set(varCR, Patch('Change Requests', varCR, {CMDBUpdated: true}));
        Patch('Change Request History', Defaults('Change Request History'), {
            Title:     Coalesce(varCR.CRNumber, "CR-" & Text(varCR.ID, "00000")),
            RequestID: varCR.ID,
            FromStage: varCR.Stage.Value,
            ToStage:   varCR.Stage.Value,
            Comment:   "✎ CMDB updated: No → Yes (confirmed from the CMDB tasker email)"
        });
        Notify("CMDB updated has been set to Yes. Thank you.", NotificationType.Success)
    )
);
```

How it works:
- **`Param("cmdb") = "done"`** is the extra part of the link. Without it, the screen opens as normal.
- **`varCR.ID = Value(Param("crid"))`** makes sure it only ticks the request the link was for, even if the person opens other requests afterwards.
- **`varCMDBLinkDone`** stops it running again when they come back to the screen.
- **The History line** starts with `✎`, so it shows as *✎ Changes (Implementation)*, like other field changes (update Part 5). Its *From* and *To* stages are the same, so the stage-email flow skips it.
- **Permissions:** the change is saved with the manager's own SharePoint permissions, so the HW and SW managers need **Edit** or **Contribute** on the Change Requests and Change Request History lists, as every app user does.

**Save** and **Publish** the app.

### 5b. The email: add the link
In the flow's **`TaskerBody`** Compose (Step 3, step 4):

1. Replace the second item of the **Please** list with:
   ```html
   <li>Click <b>✔ I've updated the CMDB</b> below to mark it done in the portal. Or open the request, set <b>CMDB updated</b> to <b>Yes</b> and click <b>Save changes</b>. Either way, add a comment with the CI IDs you changed. The change can't move on until this is done.</li>
   ```
2. Add this line just **above** the last line (the *Open … in the Change Request Portal* link), using the same web link:
   ```html
   <p><a href="YOUR-WEB-LINK&crid=@{outputs('RequestID')}&cmdb=done"><b>✔ I've updated the CMDB – mark it done</b></a></p>
   ```
   If your web link has no `?`, use `?crid=` instead of `&crid=`, and keep `&cmdb=done` after it.

**Save** the flow.

> **Click only when it's done.** The link confirms the CMDB update in one click, so the wording asks the manager to click it only after updating the CMDB. The History records who confirmed it, and when.

---

## Test

Use **TEST –** requests, and delete them and their History rows afterwards.

| # | Do this | Expect |
|---|---|---|
| 1 | Take a **Hardware** request to Implementation, add notes, and click **✔ Completed** | Within a few minutes, the HW managers get *"CMDB update required: CR-…"*, CC the CM team, with make, model and serials one per line |
| 2 | Do the same with a **Software** request | The SW managers get it, with the software name and both versions |
| 3 | Do the same with a **Network** request | Both the HW and SW managers get it, with no software or hardware rows |
| 4 | Do the same with an **Emergency** request | The email is marked **High importance** |
| 5 | Click the link in the email | The app opens on that request |
| 6 | Move a request, add a comment, and submit a new one | No tasker email; the flow's run history shows no new runs (or skipped ones) |
| 7 | Check **Stage notifications** after Step 4 | The managers get **one** tasker per Completed click, not two |
| 8 | Send a completed request back to Implementation and click Completed again | A second tasker, or none if you added the optional condition and CMDB updated was already Yes |
| 9 | *(Step 5)* As an HW manager, click **✔ I've updated the CMDB** in a tasker | The request opens; *"CMDB updated has been set to Yes"*; the field shows Yes; History shows *✎ CMDB updated: No → Yes (confirmed from the CMDB tasker email)* with their name |
| 10 | *(Step 5)* Click the same link again | *"CMDB updated was already set to Yes"*; nothing changes |
| 11 | *(Step 5)* Click the link as someone not on the CM team or the manager lists | A warning; CMDB updated stays No |
| 12 | *(Step 5)* Click the link on a request that has already moved to PIR | A warning that it can only be confirmed in Implementation |
| 13 | *(Step 5)* After clicking the link, CM clicks **Move** | It moves on, because CMDB updated is Yes |

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| The flow never runs | Trigger on the wrong list, or the condition isn't saved | The trigger must be on **Change Request History**; check the condition under **⋯ › Settings** |
| It runs for every move or comment | The trigger condition is missing | Add it as in Step 1 |
| **Get item** fails: *Item not found* | The RequestID Compose is empty | Its Inputs must be **RequestID** from the trigger |
| An expression says an action *doesn't exist* | An action wasn't renamed exactly | Rename it as in the tables; spaces become `_`, e.g. `Tasker assignees` → `body('Tasker_assignees')` |
| **Tasker assignees** fails: *must be an array* | An older From formula | Use the From in Step 3, step 1 |
| The email goes to nobody | The category is blank, or the variables are empty | Check **TaskerEmails** in the run, and the three variables' values |
| The A6 program or the details are blank | A column's internal name differs | Open **Get item › Show raw outputs** and search for the column (e.g. `Program`, `Serial`) |
| Managers get two taskers | The 6g condition is still in Stage notifications | Delete it there (Step 4) |
| *SendAs denied* | Sending from a shared mailbox without permission | The flow owner needs **Send As** on that mailbox |
| The email shows `@{...}` text | The expression was pasted as plain text | Rebuild those parts with **Expression** |
| *(Step 5)* The link opens the request but nothing is ticked, with no message | The OnVisible addition isn't there, or the link has no `&cmdb=done` | Check 5a is right after the `Set(varCR, …)` line, and that the link ends `&cmdb=done` |
| *(Step 5)* *"Only the CM team or the HW and SW managers…"* for a manager | Their email isn't in `HWManagers` or `SWManagers` exactly | Add their sign-in email in lower case to App.Formulas and republish |
| *(Step 5)* An error that the item couldn't be saved | The manager doesn't have Edit or Contribute on the lists | Give them access to the SharePoint site or lists |
