# CM-3 Change Request form: portal changes

When the Change Authority (or, for an Emergency change, the ECAB) approves a change, a flow fills in the official **CM-3 Change Request** form from the request and attaches it to the request. The flow is in its own guide: **[CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md)**. This guide holds the portal changes the form needs that aren't built yet.

**Already built (11 Dec 2026):**
1. SharePoint: `CRChangeTypes`, `CRChangeTypeOther` and `Baseline`; *Approved with conditions* and *Hold* as CAB and ECAB decisions; the **A6 Systems** list
2. App.Formulas: `CRChangeTypeChoices` and `BoardDecisionChoices`
3. New Request: *Also affects* tick boxes in the Category card, *Other change type*, and Baseline
4. Detail screen: the same tick boxes and fields
5. CAB and ECAB decisions that allow *Approved with conditions*
6. Implementer picked before the CAB
7. Change log lines for the new fields
8. Archive: nothing to change
9. *(Optional)* the program list from A6 Systems

Their full steps are in git history: `git show 43f9ac2:CR-Form/Portal-Changes.md`.

**Where each part of the form comes from:**

| Form section | Comes from |
|---|---|
| **1 Identification** | CR number, created date, title, requester name/DSN/email. Office and role come from the requester's directory profile. **eMASS ID, acronym, authorization status, ISSM and Program Manager** come from the **A6 Systems** list, one row per program |
| **2 Type and priority** | **Change types:** the Category, plus the *Also affects* tick boxes (`CRChangeTypes`). **Priority:** Emergency change type → *Emergency / IAVA CAT I*; Priority 1 or 2 → *Urgent*; otherwise *Routine*. **Temporary / test / demo** and **Requested path:** not used, left blank to fill in by hand |
| **3 From / To / Why** | **From:** Baseline. **To:** Description. **Why:** Justification |
| **4 Scope** | One row per item in the request's **Scope** table ([Scope-Table-Updates.md](../Scope-Table-Updates.md)). **Other components / PPS / interfaces:** Affected systems, shown under that name in the app |
| **5 Implementation** | **Implementer:** the Assignees. Office and role come from the first assignee's directory profile. **Window:** Planned start and end. **Rollback / back-out:** points to the Rollback Plan attached to the request |
| **6 Approval** | Originator and date submitted. **Approver:** the CAB approver, with *ISSM* or *Program Manager* ticked when they're that system's ISSM or PM. **Disposition:** the CAB (or ECAB) decision. **Conditions / justification:** the CAB (or ECAB) notes, then the Change Authority's conditions / justification from the new optional box (Step 1) |

> **How to set a property:** select the control in the **Tree view**, choose the property in the drop-down at the left of the formula bar, and paste the value into the formula bar. Unlock form cards first: **Properties › Advanced › 🔒 Unlock to change properties**.

---

## Step 1 — Change Authority conditions / justification
An optional box under the Authority decision, for any conditions the Change Authority sets or the reason for its decision. It prints in section 6 of the form, in **Conditions / justification**, under the CAB notes:

> CAB: Implement outside duty hours only.
>
> Change Authority: Approved on condition the ISSM confirms the STIG scan first.

- **Who fills it in:** the CM team, during *Change Authority*, as with the Authority decision and approver.
- **Not required:** leave it empty if there's nothing to add. Once the request moves on, it's read-only, and hidden if empty.
- **Normal changes only** (and older *Informational* ones). Emergency changes skip Change Authority, so they never show it.
- **The form is made when the request leaves Change Authority** (flow guide, 4a), so the box's text is on it.

**Time:** about 30 minutes.

### 1a. SharePoint
Add this column to **Change Requests** (**⚙ › List settings › Create column**), then refresh **Change Requests** in Studio (**Data › ⋯ › Refresh**):

| Name | Type | Settings |
|---|---|---|
| `AuthorityConditions` | Multiple lines of text | More options › *Use enhanced rich text* **off** |

### 1b. The card (`frmDetail`)
1. **Edit fields › + Add field**, tick **AuthorityConditions**, and click **Add**.
2. **Placement:** drag it to just **after AuthorityApprover**:

   > … CABDecision · CABApprover · AuthorityDecision · AuthorityApprover · **AuthorityConditions** · Assignee …

3. **Unlock** the card, and set on the **card**:

   | Property | Value |
   |---|---|
   | WidthFit | `false` |
   | Width | `frmDetail.Width - 40` |
   | Required | `false` |
   | Visible | see below |
   | DisplayMode | `If(varCR.Stage.Value = "Change Authority" && IsCM, DisplayMode.Edit, DisplayMode.View)` |

   **Visible:** from Change Authority onward, on routes that have it, and once read-only only if it was filled in:
   ```powerfx
   With({s: LookUp(Stages, Name = "Change Authority")},
       LookUp(Stages, Name = varCR.Stage.Value).Order >= s.Order &&
       Coalesce(varCR.ChangeType.Value, "Normal") in s.Types &&
       (varCR.Stage.Value = "Change Authority" || !IsBlank(ThisItem.AuthorityConditions)))
   ```
   The card is full width, so it fills its own row, and hiding it doesn't upset the 3-column layout.

4. **Title label** (`DataCardKeyN`): **Text** `"Change Authority conditions / justification"`, **Size** `FormLabelSize`, **Height** `FormLabelHeight`.
5. **Text box** (`DataCardValueN`): **Mode** `TextMode.MultiLine`, **Height** `60`, **Size** `FormLabelSize`, **HintText** `"Optional: conditions set by the Change Authority, or the reason for its decision"`.

### 1c. Change log
In the change-log formula at the start of **`frmDetail` › OnSuccess**, add this line just after the **Authority notes** line:
```powerfx
                    {f: "Authority conditions",   a: o.AuthorityConditions,                b: n.AuthorityConditions,                big: true},
```

### 1d. Archive PDF (recommended)
In **Change Request – Archive on close** (and the manual copy):
1. **`Fields`:** add this line before `"Generated"`:
   ```json
     "AuthorityConditions": "@{if(empty(body('Get_item')?['AuthorityConditions']), '—', body('Get_item')?['AuthorityConditions'])}",
   ```
2. **`Report HTML`:** in the *Change Advisory Board and Change Authority* table, add this row just after the *Authority notes* row:
   ```html
   <tr><td class="l">Authority conditions / justification</td><td class="v">@{outputs('Fields')?['AuthorityConditions']}</td></tr>
   ```

### 1e. The form
These two changes are in the **Change Request – CR form** flow ([CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md)). If you built that flow after 11 Dec, both are already in it: just check them.

**1. Trigger condition** (flow guide 4a): makes the form when the Change Authority has decided, so the box's text is on it.
1. Open the flow, click the trigger (**When an item is created**), then **⋯ › Settings**.
2. Under **Trigger conditions**, delete the old condition (it mentioned *CAB*) and **+ Add** this one, then click **Done**:
   ```
   @and(contains(createArray('Change Authority', 'Emergency CAB'), coalesce(triggerBody()?['FromStage'], '')), equals(coalesce(triggerBody()?['ToStage'], ''), 'Implementation'))
   ```
   - **Normal:** runs when a request moves Change Authority → Implementation.
   - **Emergency:** runs when it moves ECAB → Implementation (there's no Change Authority).
   - Rejections (→ *Close*) and Send back (→ an earlier stage) don't run it.
3. **Save.**

**2. `Values` › Conditions** (flow guide 4c): prints the box under the CAB notes.
1. Click the **Values** Compose and find the line that starts `"Conditions":`.
2. Replace the **whole line** with this one (keep the comma at the end if the next line starts with `"`):
   ```json
     "Conditions": "@{if(empty(body('Get_item')?['AuthorityConditions']), outputs('Board_notes'), concat(if(empty(outputs('Board_notes')), '', concat('CAB: ', outputs('Board_notes'), decodeUriComponent('%0A%0A'))), 'Change Authority: ', body('Get_item')?['AuthorityConditions']))}",
   ```
3. **Save.**

**What prints in Conditions / justification (section 6):**

| CAB notes | Change Authority box | The form shows |
|---|---|---|
| Filled in | Empty | The CAB notes only, as before |
| Filled in | Filled in | *CAB:* and the notes, a blank line, then *Change Authority:* and the box's text |
| Empty | Filled in | *Change Authority:* and the box's text |
| Empty | Empty | Blank |

Emergency requests show the ECAB notes and never have a Change Authority part.

**Nothing else changes:** the Word template, the Office Script and the Option A page already print `Conditions` as it comes. The line works before you add the SharePoint column too: an unknown column reads as empty, so the form shows the CAB notes only.

**Check:** run flow guide tests 4, 4a and 4b.

---

## Tests

| # | Do this | Expect |
|---|---|---|
| 1 | Move a Normal request into Change Authority as CM | *Change Authority conditions / justification* shows, empty and editable |
| 2 | As a non-CM user, open the same request | The box is read-only |
| 3 | As CM, type conditions, approve and Move to Implementation | Moves; History shows *✎ Authority conditions updated*; the box stays, read-only |
| 4 | Move another Normal request through Change Authority with the box empty | Moves; at Implementation the box is hidden |
| 5 | Open an Emergency request at Implementation | No Change Authority box |
| 6 | Run the flow tests in [CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md) | The form is attached when the request leaves Change Authority (or the ECAB), with the conditions in section 6 |
