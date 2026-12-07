# CM-3 Change Request form: portal changes

When the CAB (or ECAB) approves a change, a flow fills in the official **CM-3 Change Request** Word form from the request and attaches it to the request. The flow is in its own guide: **[CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md)**. This guide adds what the form needs that the portal doesn't have yet.

**Where each part of the form comes from:**

| Form section | Comes from |
|---|---|
| **1 Identification** | CR number, created date, title, requester name/DSN/email (as now). Office and role come from the requester's directory profile. **eMASS ID, acronym, authorization status, ISSM and Program Manager** come from a new **A6 Systems** list, one row per program (Step 1) |
| **2 Type and priority** | **Change types:** the Category, plus *Also affects* tick boxes in the same card (`CRChangeTypes`). **Priority:** Emergency change type → *Emergency / IAVA CAT I*; Priority 1 or 2 → *Urgent*; otherwise *Routine*. **Temporary / test / demo** and **Requested path:** new fields |
| **3 From / To / Why** | **From:** new `Baseline` field. **To:** Description. **Why:** Justification |
| **4 Scope** | The software/hardware fields (row 1, row 2 *N/A*). **Other components / PPS / interfaces:** Affected systems |
| **5 Implementation** | **Implementer:** the Assignees, who are now picked **before the CAB** (Step 6). Office and role come from the first assignee's directory profile. **Window:** Planned start and end. **Rollback / back-out:** new `BackoutPlan` field |
| **6 Approval** | Originator and date submitted. **Approver:** the CAB approver, with *ISSM* or *Program Manager* ticked when they're that system's ISSM or PM. **Disposition:** the CAB (or ECAB) decision, which gets two new options, *Approved with conditions* and *Hold*. **Conditions:** the CAB (or ECAB) notes |

**Time:** about 3 hours, then the flow guide.

## Step 1 — SharePoint
**Change Requests list:** add these columns. Type each name exactly as shown, with no spaces.

| Name | Type | Settings |
|---|---|---|
| `CRChangeTypes` | Single line of text | The app saves the ticked types here, e.g. *Hardware; Firmware / IOS / OS* |
| `CRChangeTypeOther` | Single line of text | |
| `RequestedPath` | Choice | `To be classified`, `NSI (zero-impact only)`, `SIA Required`, `Emergency / Expedited SIA` · default **To be classified** |
| `TemporaryChange` | Yes/No | Default **No** |
| `TemporaryStart` | Date and time | Date only |
| `TemporaryEnd` | Date and time | Date only |
| `Baseline` | Multiple lines of text | *Use enhanced rich text* **off** |
| `BackoutPlan` | Multiple lines of text | *Use enhanced rich text* **off** |

**CABDecision** and **ECABDecision:** open each column and add two choices, `Approved with conditions` and `Hold`, so the list reads *Pending, Approved, Approved with conditions, Hold, Rejected*.

**New list: A6 Systems.** **+ New › List › Blank list**, name it `A6 Systems`, and add:

| Name | Type | Settings |
|---|---|---|
| *Title* (exists) | | Rename it **System name**. It must match the A6 program **exactly** as the app lists it, e.g. `HERTR/GWRTR` |
| `Acronym` | Single line of text | |
| `eMASSID` | Single line of text | eMASS ID or local record |
| `AuthorizationStatus` | Single line of text | e.g. *ATO – ATD 12 Mar 2028* |
| `ISSM` | Person or Group | People only, one person |
| `ProgramManager` | Person or Group | People only, one person |
| `Active` | Yes/No | Default **Yes** |

Add one row per A6 program. Give the CM team **Edit** rights on this list and everyone else **Read**. A request with **Other** as its program has no row, so those boxes on the form stay blank.

Then, in Power Apps Studio, go to **Data**, refresh **Change Requests**, and **+ Add data › A6 Systems** (needed only for Step 9).

## Step 2 — App.Formulas
Add to the **end**:
```powerfx
// CM-3 Change Request form
CRChangeTypeChoices  = ["Hardware", "Software / image", "Firmware / IOS / OS", "Network / PPS / interconnection",
                        "Architecture / boundary", "Documentation / policy", "Personnel / privilege", "Other"];
RequestedPathChoices = ["To be classified", "NSI (zero-impact only)", "SIA Required", "Emergency / Expedited SIA"];
BoardDecisionChoices = ["Pending", "Approved", "Approved with conditions", "Hold", "Rejected"];
```
Keep `DecisionChoices` as it is. The Change Authority still uses it.

## Step 3 — New Request screen (`frmNew`)
The form's change types go **inside the Category card**, so requesters see one question:

> **Change category** [Hardware ▾]
> Also affects (tick all that apply): ☑ Hardware ☐ Software / image ☐ Firmware / IOS / OS ☐ Network / PPS / interconnection ☐ Architecture / boundary ☐ Documentation / policy ☐ Personnel / privilege ☐ Other

The box that matches the Category drop-down ticks itself and can't be unticked. Category itself doesn't change: it keeps its 3 values, and everything that uses it works as before. The ticked boxes are saved in `CRChangeTypes` by a hidden card.

1. **Edit fields › + Add field:** tick **CRChangeTypes, CRChangeTypeOther, RequestedPath, TemporaryChange, TemporaryStart, TemporaryEnd, Baseline** and **BackoutPlan**, and click **Add**.
2. **Placement:**
   - **CRChangeTypeOther** just after **Category**.
   - **RequestedPath, TemporaryChange, TemporaryStart, TemporaryEnd** just after **Impact**.
   - **Baseline** just **before** Description.
   - **BackoutPlan** just after Justification.
   - **CRChangeTypes** at the **bottom**, with the other hidden cards.
3. **Unlock** each new card, and the **Category** card, and apply the sizes from build guide 4.3.
4. **Labels and settings on each card:**

   | Card | Label Text | Visible | Required | Notes |
   |---|---|---|---|---|
   | Category | `"Change category"` | *(as now)* | *(as now)* | Tick boxes: item 5. **WidthFit** `true`, and drag the card to the full width of the form |
   | CRChangeTypes | *(any)* | `false` | `false` | Saves the tick boxes: item 6 |
   | CRChangeTypeOther | `"Other change type"` | `chkNewCT8.Value` | `chkNewCT8.Value` | |
   | RequestedPath | `"Requested path"` | `true` | `false` | Classic Drop down `drpRequestedPath`: **Items** `RequestedPathChoices`, **Default** `"To be classified"`. Card **Update** `{Value: drpRequestedPath.Selected.Value}` |
   | TemporaryChange | `"Temporary / test / demo?"` | `true` | `false` | Toggle: **TrueText** `"Yes"`, **FalseText** `"No"` |
   | TemporaryStart | `"Temporary from"` | `DataCardValueT.Value` *(the TemporaryChange toggle)* | same as Visible | |
   | TemporaryEnd | `"Temporary until"` | same as TemporaryStart | same as Visible | |
   | Baseline | `"From: current approved baseline"` | `true` | `true` | Text box **Mode** `TextMode.MultiLine`, **Height** `60`, **HintText** `"What is authorized today: make / model / version / firmware / document / PPS / setting"` |
   | BackoutPlan | `"Rollback / back-out plan"` | `true` | `true` | Text box **Mode** `TextMode.MultiLine`, **Height** `60`, **HintText** `"How the approved baseline is restored if the change fails"` |

   Rename the **Description** card's label to `"To: what will be different"` and the **Justification** label to `"Why"` if you want them to read like the form. The column names don't change.
5. **The tick boxes, inside the Category card.** Select the **Category** card and insert:
   - **A Text label** `lblAlsoAffects`: **Text** `"Also affects (tick all that apply):"`, **X** `DataCardKeyN.X` *(the card's title label)*, **Y** `drpCategory.Y + drpCategory.Height + 6`, **Height** `28`, **Size** `FormLabelSize`, **Width** `Parent.Width - 40`.
   - **8 classic Check box controls** named `chkNewCT1` to `chkNewCT8`. Build one and copy it 7 times. On each, with `n` = its number (1–8):

     | Property | Value |
     |---|---|
     | Text | `Index(CRChangeTypeChoices, n).Value` |
     | Reset | `varResetNew` |
     | Width | `(Parent.Width - 40) / 4` |
     | X | `20 + Mod(n - 1, 4) * Self.Width` |
     | Y | `lblAlsoAffects.Y + lblAlsoAffects.Height + RoundDown((n - 1) / 4, 0) * 34` |
     | Height / Size | `32` / `FormLabelSize` |

   - **The three boxes that match a category** tick themselves and are locked. Use the category's name: `"Hardware"` on box 1, `"Software"` on box 2, `"Network"` on box 4:

     | Box | Default | DisplayMode |
     |---|---|---|
     | 1, 2, 4 | `drpCategory.Selected.Value = "Hardware"` | `If(drpCategory.Selected.Value = "Hardware", DisplayMode.Disabled, DisplayMode.Edit)` |
     | 3, 5, 6, 7, 8 | `false` | `DisplayMode.Edit` |

   - **Category card › Height:** `chkNewCT8.Y + chkNewCT8.Height + 6`

   If you change the category, the old category's box unticks and the new one ticks. Other ticks stay.
6. **CRChangeTypes card › Update** (the hidden card):
   ```powerfx
   Concat(
       Filter(
           Table({t: Index(CRChangeTypeChoices, 1).Value, on: chkNewCT1.Value}, {t: Index(CRChangeTypeChoices, 2).Value, on: chkNewCT2.Value},
                 {t: Index(CRChangeTypeChoices, 3).Value, on: chkNewCT3.Value}, {t: Index(CRChangeTypeChoices, 4).Value, on: chkNewCT4.Value},
                 {t: Index(CRChangeTypeChoices, 5).Value, on: chkNewCT5.Value}, {t: Index(CRChangeTypeChoices, 6).Value, on: chkNewCT6.Value},
                 {t: Index(CRChangeTypeChoices, 7).Value, on: chkNewCT7.Value}, {t: Index(CRChangeTypeChoices, 8).Value, on: chkNewCT8.Value}),
           on),
       t, "; ")
   ```
   A hidden card is still saved, so this works although no one sees the card.
7. **CRChangeTypeOther card › Update:** `If(chkNewCT8.Value, DataCardValueN.Text, Blank())`
8. **TemporaryStart / TemporaryEnd cards › Update:** `If(DataCardValueT.Value, DataCardValueN.SelectedDate, Blank())`, using the TemporaryChange toggle's name and that card's own date picker.

Category is already required, and its box ticks itself, so every request has at least one change type. No extra check is needed in `btnSubmit`.

> **Why tick boxes and not a multi-select drop-down?** The card combo boxes don't show their choices in this environment ([Troubleshooting-Notes](../Troubleshooting-Notes.md), Issue 1), and classic Drop downs only take one value.

## Step 4 — Detail screen (`frmDetail`)
1. **Edit fields › + Add field:** add the same eight fields, in the same places as Step 3. **CRChangeTypes** goes at the bottom, hidden.
2. **Labels and Visible:** as in Step 3, except:
   - **RequestedPath**, **TemporaryChange**, **Baseline** and **BackoutPlan:** **Visible** `true`.
   - **CRChangeTypeOther:** **Visible** `chkCT8.Value`.
   - **TemporaryStart** and **TemporaryEnd:** **Visible** the TemporaryChange toggle's value.
3. **DisplayMode:**
   - **BackoutPlan:** editable in *Requested*, and by the CM team until the CAB. This lets CM add it to a request that's already past Requested:
     ```powerfx
     If(varCR.Stage.Value = "Requested" ||
        (IsCM && LookUp(Stages, Name = varCR.Stage.Value).Order < LookUp(Stages, Name = "Emergency CAB").Order),
        DisplayMode.Edit, DisplayMode.View)
     ```
   - **All the others:** `If(varCR.Stage.Value = "Requested", DisplayMode.Edit, DisplayMode.View)`, as for the other request fields.
4. **Tick boxes in the Category card:** the same label and 8 check boxes as Step 3, item 5, named `lblAlsoAffectsDetail` and `chkCT1` to `chkCT8`. Position the label under `drpCategoryDetail` instead of `drpCategory`, and leave out **Reset**. The other differences:

   | Box | Default | DisplayMode |
   |---|---|---|
   | 1, 2, 4 | `Index(CRChangeTypeChoices, n).Value in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ") \|\| Coalesce(drpCategoryDetail.Selected.Value, ThisItem.Category.Value) = "Hardware"` | `If(Coalesce(drpCategoryDetail.Selected.Value, ThisItem.Category.Value) = "Hardware", DisplayMode.Disabled, Parent.DisplayMode)` |
   | 3, 5, 6, 7, 8 | `Index(CRChangeTypeChoices, n).Value in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ")` | `Parent.DisplayMode` |

   Again use `"Software"` on box 2 and `"Network"` on box 4. Requests made before this update have no CRChangeTypes, so they show just their category's box ticked.

   The hidden **CRChangeTypes** card's **Update** is the Step 3 formula with `chkCT…` instead of `chkNewCT…`. Set the **Category card › Height** to `chkCT8.Y + chkCT8.Height + 6`. When the card is read-only, the boxes show greyed out but still ticked.
5. **RequestedPath:** a classic Drop down `drpRequestedPathDetail`, with **Items** `RequestedPathChoices` and **Default** `Coalesce(ThisItem.RequestedPath.Value, "To be classified")`. The card's **Update** is `{Value: drpRequestedPathDetail.Selected.Value}`. Add the read-only label from build guide 5.4, with `Coalesce(ThisItem.RequestedPath.Value, "To be classified")`.

## Step 5 — CAB and ECAB decisions
1. **`drpCABDecision` › Items** and **`drpECABDecision` › Items:** `BoardDecisionChoices`.
2. **`frmDetail` › OnSuccess**, `"advance"` section: change the two rules so *Approved with conditions* can also move on:
   ```powerfx
                cur.Name = "Emergency CAB" && !(varCR.ECABDecision.Value in ["Approved", "Approved with conditions"]),
                    Notify("The ECAB decision must be Approved (or Approved with conditions) before this change can move on.", NotificationType.Error),
                cur.Name = "Change Advisory Board" && !(varCR.CABDecision.Value in ["Approved", "Approved with conditions"]),
                    Notify("The CAB decision must be Approved (or Approved with conditions) before this change can move on.", NotificationType.Error),
   ```
   **Hold** keeps the request at the CAB until the decision changes. Put the conditions, or the reason for the hold, in the **CAB notes** (or **ECAB notes**), because they print on the form.

## Step 6 — Implementer picked before the CAB
1. **Assignee card:**
   - **Visible:** `true`
   - **DisplayMode:** the CM team can set it from *Requested* until Implementation, and anyone can set it during Implementation, as now:
     ```powerfx
     If(varCR.Stage.Value = "Implementation" ||
        (IsCM && LookUp(Stages, Name = varCR.Stage.Value).Order < LookUp(Stages, Name = "Implementation").Order),
        DisplayMode.Edit, DisplayMode.View)
     ```
2. **`frmDetail` › OnSuccess**, `"advance"` section: add these two rules at the **start** of the `If(`, before the TRB rule:
   ```powerfx
                nxt.Name in ["Change Advisory Board", "Emergency CAB"] && CountRows(varCR.Assignee) = 0,
                    Notify("Pick the implementer (Assignees) before this change goes to the " & If(nxt.Name = "Emergency CAB", "ECAB", "CAB") & ".", NotificationType.Error),
                nxt.Name in ["Change Advisory Board", "Emergency CAB"] && IsBlank(varCR.BackoutPlan),
                    Notify("Add the rollback / back-out plan before this change goes to the " & If(nxt.Name = "Emergency CAB", "ECAB", "CAB") & ".", NotificationType.Error),
   ```
   Standard changes never go to a board, so they aren't affected.

## Step 7 — Change log
In the change-log formula at the start of **`frmDetail` › OnSuccess**, add these lines to the `Table(…)`. Put the short ones after **Affected systems**, and the two long ones (`big: true`) after **Justification**.
```powerfx
                    {f: "Change types",           a: o.CRChangeTypes,                      b: n.CRChangeTypes,                      big: false},
                    {f: "Other change type",      a: o.CRChangeTypeOther,                  b: n.CRChangeTypeOther,                  big: false},
                    {f: "Requested path",         a: o.RequestedPath.Value,                b: n.RequestedPath.Value,                big: false},
                    {f: "Temporary",              a: If(o.TemporaryChange, "Yes", "No"),   b: If(n.TemporaryChange, "Yes", "No"),   big: false},
                    {f: "Temporary from",         a: Text(o.TemporaryStart, "dd mmm yyyy"), b: Text(n.TemporaryStart, "dd mmm yyyy"), big: false},
                    {f: "Temporary until",        a: Text(o.TemporaryEnd, "dd mmm yyyy"),  b: Text(n.TemporaryEnd, "dd mmm yyyy"),  big: false},
```
```powerfx
                    {f: "Baseline (from)",        a: o.Baseline,                           b: n.Baseline,                           big: true},
                    {f: "Back-out plan",          a: o.BackoutPlan,                        b: n.BackoutPlan,                        big: true},
```

## Step 8 — Archive
Nothing to change. The filled form is an attachment on the request, so the archive flow files it with the other attachments when the change closes.

## Step 9 — Optional: the program list from A6 Systems
To keep the program list in one place, so a new program needs only a row in **A6 Systems**, replace `A6Programs` in App.Formulas with:
```powerfx
A6Programs = Ungroup(
    Table({v: ForAll(Sort(Filter('A6 Systems', Active), Title), {Value: Title})},
          {v: Table({Value: "Other"})}),
    v);
```
Programs that are no longer used can be hidden by setting **Active** to No. Requests that already have them keep their value.

## Tests

| # | Do this | Expect |
|---|---|---|
| 1 | New Request: choose **Hardware**, then switch to **Software** | The Hardware box ticks and locks, then unticks; the Software box ticks and locks. Other ticks stay |
| 2 | Tick **Other** | *Other change type* appears and is required |
| 3 | Turn **Temporary / test / demo** on | *Temporary from* and *until* appear and are required |
| 4 | Submit a Hardware request with **Firmware** also ticked | SharePoint shows *Hardware; Firmware / IOS / OS* in CRChangeTypes; Requested path *To be classified* |
| 5 | Open it on the detail screen, and an older request | The same boxes are ticked, read-only after Requested; the older request shows just its category ticked |
| 6 | As CM, move a Normal request from TRB to CAB with no Assignees | *Pick the implementer (Assignees)…* |
| 7 | Pick an assignee as CM in TRB, then move to CAB | Moves; Assignees stay read-only for non-CM users until Implementation |
| 8 | At CAB, choose **Hold** and click Move | *The CAB decision must be Approved…*; it stays at CAB |
| 9 | Choose **Approved with conditions**, add the conditions to CAB notes, pick the CAB approver and Move | Moves to Change Authority; History shows the decision change |
| 10 | Run the flow tests in CR-Form-Flow-Guide.md | The form is attached to the request |
