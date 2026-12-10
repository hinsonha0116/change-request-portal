# CM-3 Change Request form: portal changes

When the CAB (or ECAB) approves a change, a flow fills in the official **CM-3 Change Request** Word form from the request and attaches it to the request. The flow is in its own guide: **[CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md)**. This guide adds what the form needs that the portal doesn't have yet.

**Where each part of the form comes from:**

| Form section | Comes from |
|---|---|
| **1 Identification** | CR number, created date, title, requester name/DSN/email (as now). Office and role come from the requester's directory profile. **eMASS ID, acronym, authorization status, ISSM and Program Manager** come from a new **A6 Systems** list, one row per program |
| **2 Type and priority** | **Change types:** the Category, plus *Also affects* tick boxes in the same card (`CRChangeTypes`). **Priority:** Emergency change type → *Emergency / IAVA CAT I*; Priority 1 or 2 → *Urgent*; otherwise *Routine*. **Temporary / test / demo** and **Requested path:** not used, left blank to fill in by hand |
| **3 From / To / Why** | **From:** new `Baseline` field. **To:** Description. **Why:** Justification |
| **4 Scope** | One row per item in the request's **Scope** table ([Scope-Table-Updates.md](../Scope-Table-Updates.md)). **Other components / PPS / interfaces:** Affected systems, shown under that name in the app |
| **5 Implementation** | **Implementer:** the Assignees, who are now picked **before the CAB**. Office and role come from the first assignee's directory profile. **Window:** Planned start and end. **Rollback / back-out:** points to the Rollback Plan attached to the request |
| **6 Approval** | Originator and date submitted. **Approver:** the CAB approver, with *ISSM* or *Program Manager* ticked when they're that system's ISSM or PM. **Disposition:** the CAB (or ECAB) decision, which gets two new options, *Approved with conditions* and *Hold*. **Conditions:** the CAB (or ECAB) notes |

**Time:** about 3 hours, then the flow guide.

> **How to set a property:** select the control in the **Tree view**, choose the property in the drop-down at the left of the formula bar, and paste the value into the formula bar. Unlock form cards first: **Properties › Advanced › 🔒 Unlock to change properties**.

---

## Step 1 — SharePoint

### 1a. New columns on Change Requests
Open the **Change Requests** list, then **⚙ › List settings › Create column**, and add these. Type each name exactly as shown, with no spaces.

| Name | Type | Settings |
|---|---|---|
| `CRChangeTypes` | Single line of text | The app saves the ticked types here, e.g. *Hardware; Firmware / IOS / OS* |
| `CRChangeTypeOther` | Single line of text | |
| `Baseline` | Multiple lines of text | More options › *Use enhanced rich text* **off** |

### 1b. Two new board decisions
In the same list settings, open **CABDecision**, add two choices, `Approved with conditions` and `Hold`, and click **OK**. The list then reads *Pending, Approved, Approved with conditions, Hold, Rejected*. Do the same for **ECABDecision**.

### 1c. The A6 Systems list
1. On the site, click **+ New › List › Blank list**, name it `A6 Systems`, and click **Create**.
2. Add these columns:

   | Name | Type | Settings |
   |---|---|---|
   | *Title* (exists) | | Rename it **System name**. It must match the A6 program **exactly** as the app lists it, e.g. `HERTR/GWRTR` |
   | `Acronym` | Single line of text | |
   | `eMASSID` | Single line of text | eMASS ID or local record |
   | `AuthorizationStatus` | Single line of text | e.g. *ATO – ATD 12 Mar 2028* |
   | `ISSM` | Person or Group | People only, one person |
   | `ProgramManager` | Person or Group | People only, one person |
   | `Active` | Yes/No | Default **Yes** |

3. Add one row per A6 program. A request with **Other** as its program has no row, so those boxes on the form stay blank.
4. **Permissions:** give the CM team **Edit** rights on this list and everyone else **Read** (**⚙ › List settings › Permissions for this list**).

### 1d. Refresh the app's data
In Power Apps Studio, go to **Data**, click **⋯** next to **Change Requests**, then **Refresh**. If you'll also take the program list from A6 Systems (Step 9), click **+ Add data** and add **A6 Systems** too.

---

## Step 2 — App.Formulas
Select **App**, choose **Formulas**, and add this to the **end**:
```powerfx
// CM-3 Change Request form
CRChangeTypeChoices  = ["Hardware", "Software / image", "Firmware / IOS / OS", "Network / PPS / interconnection",
                        "Architecture / boundary", "Documentation / policy", "Personnel / privilege", "Other"];
BoardDecisionChoices = ["Pending", "Approved", "Approved with conditions", "Hold", "Rejected"];
```
Keep `DecisionChoices` as it is. The Change Authority still uses it.

---

## Step 3 — New Request screen (`frmNew`)
The form's change types go **inside the Category card**, so requesters see one question:

> **Change category** [Hardware ▾]
> Also affects (tick all that apply): ☑ Hardware ☐ Software / image ☐ Firmware / IOS / OS ☐ Network / PPS / interconnection ☐ Architecture / boundary ☐ Documentation / policy ☐ Personnel / privilege ☐ Other

The box that matches the Category drop-down ticks itself and can't be unticked. Category itself doesn't change: it keeps its 3 values, and everything that uses it works as before. A hidden card saves the ticked boxes in `CRChangeTypes`.

### 3a. Add the fields
1. Select `frmNew`, click **Edit fields › + Add field**, tick **CRChangeTypes**, **CRChangeTypeOther** and **Baseline**, and click **Add**.
2. Drag them into place in **Edit fields**:
   - **CRChangeTypeOther** just after **Category**.
   - **Baseline** just **before** Description.
   - **CRChangeTypes** at the **bottom**, with the other hidden cards.
3. **Unlock** the three new cards and the **Category** card.

### 3b. Baseline card
- **Card:** **Visible** `true`, **Required** `true`.
- **Title label** (`DataCardKeyN`): **Text** `"From: current approved baseline"`, **Size** `FormLabelSize`, **Height** `FormLabelHeight`.
- **Text box** (`DataCardValueN`): **Mode** `TextMode.MultiLine`, **Height** `60`, **Size** `FormLabelSize`, **HintText** `"What is authorized today: make / model / version / firmware / document / PPS / setting"`.

Optional, so the screen reads like the form: set the **Description** card's title label to `"To: what will be different"` and the **Justification** card's title label to `"Why"`. The column names don't change.

### 3c. The tick boxes, inside the Category card
1. **Category card:** **WidthFit** `true`, then drag the card's right edge until it snaps to the form's right edge. Set its title label's **Text** to `"Change category"`.
2. Select the **Category** card and insert a **Text label**. Rename it `lblAlsoAffects` and set:

   | Property | Value |
   |---|---|
   | Text | `"Also affects (tick all that apply):"` |
   | X | `DataCardKeyN.X` *(the Category card's title label)* |
   | Y | `drpCategory.Y + drpCategory.Height + 6` |
   | Width / Height | `Parent.Width - 40` / `28` |
   | Size | `FormLabelSize` |

3. With the Category card still selected, insert a classic **Check box** and set the properties below. Then copy and paste it 7 times inside the same card, so there are 8.

   | Property | Value |
   |---|---|
   | Reset | `varResetNew` |
   | Width | `(Parent.Width - 40) / 4` |
   | Height / Size | `32` / `FormLabelSize` |
   | X | `20 + Mod(n - 1, 4) * Self.Width` |
   | Y | `lblAlsoAffects.Y + lblAlsoAffects.Height + RoundDown((n - 1) / 4, 0) * 34` |

   In **X** and **Y**, replace `n` with the box's number from the table in item 4: for example, box 3's **X** is `20 + Mod(3 - 1, 4) * Self.Width`. The boxes then sit in two rows of four.

4. Rename each box and set its **Text**, **Default** and **DisplayMode**:

   | n | Name | Text | Default | DisplayMode |
   |---|---|---|---|---|
   | 1 | `chkNewCT1` | `"Hardware"` | `drpCategory.Selected.Value = "Hardware"` | `If(drpCategory.Selected.Value = "Hardware", DisplayMode.Disabled, DisplayMode.Edit)` |
   | 2 | `chkNewCT2` | `"Software / image"` | `drpCategory.Selected.Value = "Software"` | `If(drpCategory.Selected.Value = "Software", DisplayMode.Disabled, DisplayMode.Edit)` |
   | 3 | `chkNewCT3` | `"Firmware / IOS / OS"` | `false` | `DisplayMode.Edit` |
   | 4 | `chkNewCT4` | `"Network / PPS / interconnection"` | `drpCategory.Selected.Value = "Network"` | `If(drpCategory.Selected.Value = "Network", DisplayMode.Disabled, DisplayMode.Edit)` |
   | 5 | `chkNewCT5` | `"Architecture / boundary"` | `false` | `DisplayMode.Edit` |
   | 6 | `chkNewCT6` | `"Documentation / policy"` | `false` | `DisplayMode.Edit` |
   | 7 | `chkNewCT7` | `"Personnel / privilege"` | `false` | `DisplayMode.Edit` |
   | 8 | `chkNewCT8` | `"Other"` | `false` | `DisplayMode.Edit` |

   When the requester changes the category, the old category's box unticks and the new one ticks. Their other ticks stay.
5. **Category card › Height:** `chkNewCT8.Y + chkNewCT8.Height + 6`

### 3d. The hidden CRChangeTypes card
- **Card:** **Visible** `false`, **Required** `false`.
- **Update:**
  ```powerfx
  Concat(
      Filter(
          Table({t: "Hardware",                        on: chkNewCT1.Value},
                {t: "Software / image",                on: chkNewCT2.Value},
                {t: "Firmware / IOS / OS",             on: chkNewCT3.Value},
                {t: "Network / PPS / interconnection", on: chkNewCT4.Value},
                {t: "Architecture / boundary",         on: chkNewCT5.Value},
                {t: "Documentation / policy",          on: chkNewCT6.Value},
                {t: "Personnel / privilege",           on: chkNewCT7.Value},
                {t: "Other",                           on: chkNewCT8.Value}),
          on),
      t, "; ")
  ```
A hidden card is still saved when the form is submitted, so this works although no one sees the card.

### 3e. CRChangeTypeOther card
- **Card:** **Visible** `chkNewCT8.Value`, **Required** `chkNewCT8.Value`, **Update** `If(chkNewCT8.Value, DataCardValueN.Text, Blank())` *(the card's text box)*.
- **Title label:** **Text** `"Other change type"`, **Size** `FormLabelSize`, **Height** `FormLabelHeight`.
- **Text box:** **Size** `FormLabelSize`, **Height** `FormValueHeight`.

Category is already required, and its box ticks itself, so every request has at least one change type. No extra check is needed in `btnSubmit`.

> **Why tick boxes and not a multi-select drop-down?** The card combo boxes don't show their choices in this environment ([Troubleshooting-Notes](../Troubleshooting-Notes.md), Issue 1), and classic Drop downs only take one value.

---

## Step 4 — Detail screen (`frmDetail`)
The detail screen gets the same Category card with tick boxes. Here the boxes show what was saved, and they're read-only once the request has left *Requested*.

### 4a. Add the fields
1. Select `frmDetail`, click **Edit fields › + Add field**, tick **CRChangeTypes**, **CRChangeTypeOther** and **Baseline**, and click **Add**.
2. Drag them into place in **Edit fields**:
   - **CRChangeTypeOther** just after **Category**.
   - **Baseline** just **before** Description.
   - **CRChangeTypes** at the **bottom**, with the other hidden cards.
3. **Unlock** the three new cards and the **Category** card.

### 4b. Baseline card
- **Card:** **Visible** `true`, **DisplayMode** `If(varCR.Stage.Value = "Requested", DisplayMode.Edit, DisplayMode.View)`.
- **Title label:** **Text** `"From: current approved baseline"`, **Size** `FormLabelSize`, **Height** `FormLabelHeight`.
- **Text box:** **Mode** `TextMode.MultiLine`, **Height** `60`, **Size** `FormLabelSize`.

If you renamed the Description and Justification labels on New Request, rename them here too: `"To: what will be different"` and `"Why"`.

### 4c. The tick boxes, inside the Category card
1. **Category card:** **WidthFit** `true`, then drag the card's right edge until it snaps to the form's right edge. Set its title label's **Text** to `"Change category"`.
2. Select the **Category** card and insert a **Text label**. Rename it `lblAlsoAffectsDetail` and set:

   | Property | Value |
   |---|---|
   | Text | `"Also affects (tick all that apply):"` |
   | X | `DataCardKeyN.X` *(the Category card's title label)* |
   | Y | `DataCardKeyN.Y + DataCardKeyN.Height + FormValueHeight + 6` |
   | Width / Height | `Parent.Width - 40` / `28` |
   | Size | `FormLabelSize` |

   This **Y** puts the label under the category value, whatever that control is called.
3. With the Category card still selected, insert a classic **Check box** and set the properties below. Then copy and paste it 7 times inside the same card, so there are 8.

   | Property | Value |
   |---|---|
   | Width | `(Parent.Width - 40) / 4` |
   | Height / Size | `32` / `FormLabelSize` |
   | X | `20 + Mod(n - 1, 4) * Self.Width` |
   | Y | `lblAlsoAffectsDetail.Y + lblAlsoAffectsDetail.Height + RoundDown((n - 1) / 4, 0) * 34` |

   In **X** and **Y**, replace `n` with the box's number from the table in item 4. There's no **Reset** on this screen.
4. Rename each box and set its **Text**, **Default** and **DisplayMode**. The boxes show the saved types. The box for the request's category is always ticked and locked, which also covers requests made before this update.

   | n | Name | Text | Default | DisplayMode |
   |---|---|---|---|---|
   | 1 | `chkCT1` | `"Hardware"` | `"Hardware" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ") \|\| ThisItem.Category.Value = "Hardware"` | `If(ThisItem.Category.Value = "Hardware", DisplayMode.Disabled, Parent.DisplayMode)` |
   | 2 | `chkCT2` | `"Software / image"` | `"Software / image" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ") \|\| ThisItem.Category.Value = "Software"` | `If(ThisItem.Category.Value = "Software", DisplayMode.Disabled, Parent.DisplayMode)` |
   | 3 | `chkCT3` | `"Firmware / IOS / OS"` | `"Firmware / IOS / OS" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ")` | `Parent.DisplayMode` |
   | 4 | `chkCT4` | `"Network / PPS / interconnection"` | `"Network / PPS / interconnection" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ") \|\| ThisItem.Category.Value = "Network"` | `If(ThisItem.Category.Value = "Network", DisplayMode.Disabled, Parent.DisplayMode)` |
   | 5 | `chkCT5` | `"Architecture / boundary"` | `"Architecture / boundary" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ")` | `Parent.DisplayMode` |
   | 6 | `chkCT6` | `"Documentation / policy"` | `"Documentation / policy" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ")` | `Parent.DisplayMode` |
   | 7 | `chkCT7` | `"Personnel / privilege"` | `"Personnel / privilege" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ")` | `Parent.DisplayMode` |
   | 8 | `chkCT8` | `"Other"` | `"Other" in Split(Coalesce(ThisItem.CRChangeTypes, ""), "; ")` | `Parent.DisplayMode` |

   `Parent.DisplayMode` is the Category card's, so the boxes can be changed only while the request is in *Requested*. Afterwards they show greyed out, still ticked.
5. **Category card › Height:** `chkCT8.Y + chkCT8.Height + 6`

> **The locked box follows the saved category.** If someone changes the category on the detail screen in *Requested*, the locked box moves after **Save changes**. To make it move straight away, select the drop-down inside your Category card in the Tree view and note its name. Then, in boxes 1, 2 and 4, replace `ThisItem.Category.Value` with `Coalesce(ThatName.Selected.Value, ThisItem.Category.Value)`.

### 4d. The hidden CRChangeTypes card
- **Card:** **Visible** `false`.
- **Update:**
  ```powerfx
  Concat(
      Filter(
          Table({t: "Hardware",                        on: chkCT1.Value},
                {t: "Software / image",                on: chkCT2.Value},
                {t: "Firmware / IOS / OS",             on: chkCT3.Value},
                {t: "Network / PPS / interconnection", on: chkCT4.Value},
                {t: "Architecture / boundary",         on: chkCT5.Value},
                {t: "Documentation / policy",          on: chkCT6.Value},
                {t: "Personnel / privilege",           on: chkCT7.Value},
                {t: "Other",                           on: chkCT8.Value}),
          on),
      t, "; ")
  ```

### 4e. CRChangeTypeOther card
- **Card:** **Visible** `chkCT8.Value`, **DisplayMode** `If(varCR.Stage.Value = "Requested", DisplayMode.Edit, DisplayMode.View)`, **Update** `If(chkCT8.Value, DataCardValueN.Text, Blank())` *(the card's text box)*.
- **Title label:** **Text** `"Other change type"`, **Size** `FormLabelSize`, **Height** `FormLabelHeight`.
- **Text box:** **Size** `FormLabelSize`, **Height** `FormValueHeight`.

---

## Step 5 — CAB and ECAB decisions
1. In `frmDetail`, select **`drpCABDecision`** and set **Items** to `BoardDecisionChoices`. Do the same for **`drpECABDecision`**.
2. Open **`frmDetail` › OnSuccess**. In the `"advance"` section, find the two rules that check the ECAB and CAB decisions, and replace them with these, so *Approved with conditions* can also move on:
   ```powerfx
                cur.Name = "Emergency CAB" && !(varCR.ECABDecision.Value in ["Approved", "Approved with conditions"]),
                    Notify("The ECAB decision must be Approved (or Approved with conditions) before this change can move on.", NotificationType.Error),
                cur.Name = "Change Advisory Board" && !(varCR.CABDecision.Value in ["Approved", "Approved with conditions"]),
                    Notify("The CAB decision must be Approved (or Approved with conditions) before this change can move on.", NotificationType.Error),
   ```
**Hold** keeps the request at the CAB until the decision changes. Put the conditions, or the reason for the hold, in the **CAB notes** (or **ECAB notes**), because they print on the form.

---

## Step 6 — Implementer picked before the CAB
1. In `frmDetail`, select the **Assignee** card and set:
   - **Visible:** `true`
   - **DisplayMode:** the CM team can set it from *Requested* until Implementation, and anyone can set it during Implementation, as now:
     ```powerfx
     If(varCR.Stage.Value = "Implementation" ||
        (IsCM && LookUp(Stages, Name = varCR.Stage.Value).Order < LookUp(Stages, Name = "Implementation").Order),
        DisplayMode.Edit, DisplayMode.View)
     ```
2. Open **`frmDetail` › OnSuccess**. In the `"advance"` section, add this rule at the **start** of the `If(`, before the TRB rule:
   ```powerfx
                nxt.Name in ["Change Advisory Board", "Emergency CAB"] && CountRows(varCR.Assignee) = 0,
                    Notify("Pick the implementer (Assignees) before this change goes to the " & If(nxt.Name = "Emergency CAB", "ECAB", "CAB") & ".", NotificationType.Error),
   ```
Standard changes never go to a board, so they aren't affected.

---

## Step 7 — Change log
Open **`frmDetail` › OnSuccess** and find the change-log formula at the start: the `Table(…)` of fields that writes the *✎ Changes* History line.
1. Add these two lines just after the **Affected systems** line:
   ```powerfx
                    {f: "Change types",           a: o.CRChangeTypes,                      b: n.CRChangeTypes,                      big: false},
                    {f: "Other change type",      a: o.CRChangeTypeOther,                  b: n.CRChangeTypeOther,                  big: false},
   ```
2. Add this line just after the **Justification** line:
   ```powerfx
                    {f: "Baseline (from)",        a: o.Baseline,                           b: n.Baseline,                           big: true},
   ```

---

## Step 8 — Archive
Nothing to change. The filled form is an attachment on the request, so the archive flow files it with the other attachments when the change closes.

---

## Step 9 — Optional: the program list from A6 Systems
To keep the program list in one place, so a new program needs only a row in **A6 Systems**:
1. In Studio, go to **Data**, click **+ Add data**, and add the **A6 Systems** list if it isn't there yet.
2. Select **App**, choose **Formulas**, and replace the `A6Programs` line with:
   ```powerfx
   A6Programs = Ungroup(
       Table({v: ForAll(Sort(Filter('A6 Systems', Active), Title), {Value: Title})},
             {v: Table({Value: "Other"})}),
       v);
   ```
Programs that are no longer used can be hidden by setting **Active** to No in A6 Systems. Requests that already have them keep their value.

---

## Tests

| # | Do this | Expect |
|---|---|---|
| 1 | New Request: choose **Hardware**, then switch to **Software** | The Hardware box ticks and locks, then unticks; the Software box ticks and locks. Other ticks stay |
| 2 | Tick **Other** | *Other change type* appears and is required |
| 3 | Submit a Hardware request with **Firmware** also ticked | SharePoint shows *Hardware; Firmware / IOS / OS* in CRChangeTypes |
| 4 | Open it on the detail screen, and an older request | The same boxes are ticked, read-only after Requested; the older request shows just its category ticked |
| 5 | As CM, move a Normal request from TRB to CAB with no Assignees | *Pick the implementer (Assignees)…* |
| 6 | Pick an assignee as CM in TRB, then move to CAB | Moves; Assignees stay read-only for non-CM users until Implementation |
| 7 | At CAB, choose **Hold** and click Move | *The CAB decision must be Approved…*; it stays at CAB |
| 8 | Choose **Approved with conditions**, add the conditions to CAB notes, pick the CAB approver and Move | Moves to Change Authority; History shows the decision change |
| 9 | Run the flow tests in [CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md) | The form is attached to the request |
