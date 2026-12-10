# Scope table: any number of configuration items on a request

The software and hardware fields are replaced by one **Scope** table, laid out like section 4 of the CM-3 form. Requesters add a row for each configuration item being changed, as many as they need.

| # | Configuration item | Make / model / version (baseline) | What will differ |
|---|---|---|---|
| 1 | Core switch 1 | Cisco C9500-48Y4C, IOS-XE 17.6.4, S/N FDO1234A1BC | IOS-XE 17.9.5 |
| 2 | Core switch 2 | Cisco C9500-48Y4C, IOS-XE 17.6.4, S/N FDO1234A1BD | IOS-XE 17.9.5 |
| 3 | Switch configuration | Baseline config v12 | Config v13 (new uplink VLANs) |

**What changes:**
- **Removed from the app:** Software name, Current version, New version, Make, Model, Serial number(s) and New serial number(s).
- **Added:** the **Scope** table, on New Request and the detail screen, for every category (Software, Hardware and Network). At least one row is required.
- **Kept and renamed:** **Affected systems** now shows as **Other components / PPS / interfaces**, and is optional. It still fills the form's *Other components / PPS / interfaces in scope* box.
- **Where the table goes:**
  - the **CM-3 form**: one row of section 4 per item, however many there are
  - the **CMDB tasker** email
  - the **archive PDF**
  - the **new-request email**
- **Change log:** an edit to the table shows in History as *✎ Scope updated*.

**How it's stored:** one new column, **ScopeItems**, holds the rows as text, e.g. `[{"Item":"Core switch 1","Baseline":"…","Change":"…"}]`. There's no new list, and nothing changes in permissions.

**Before you start:**
- The app updates of 4 Dec 2026 (Parts 1–7, including Part 5's change log and Part 6's software and hardware fields) are built.
- The CM-3 form flow ([CR-Form/CR-Form-Flow-Guide.md](CR-Form/CR-Form-Flow-Guide.md)) is built, or you build it from that guide after this update, with the changes in Step 8.

**Time:** about 3 hours.

| Step | What | Time |
|---|---|---|
| 1 | SharePoint column | 5 min |
| 2 | New Request screen | 45 min |
| 3 | Detail screen | 40 min |
| 4 | Change log | 5 min |
| 5 | New-request email | 15 min |
| 6 | CMDB tasker email | 15 min |
| 7 | Archive PDF | 20 min |
| 8 | CM-3 form flow | 20 min |
| 9 | Existing requests and the old columns | 15 min |
| 10 | Tests | 20 min |

---

## Step 1 — SharePoint (Change Requests list)

1. Open the **Change Requests** list, click **+ Add column › Multiple lines of text › Next**.
2. **Name:** `ScopeItems`. Type it in one go, exactly as shown.
3. **More options:** turn **Use enhanced rich text** **off**. Click **Save**.
4. In Power Apps Studio, go to **Data**, click **⋯** next to **Change Requests**, then **Refresh**.

**Don't delete the old columns** (SoftwareName, CurrentVersion, NewVersion, HardwareMake, HardwareModel, SerialNumbers, NewSerialNumbers) yet. Open requests still have values in them. Step 9 covers them.

**AffectedSystems stays as it is.** Only its label in the app changes. Renaming the column in SharePoint would change how the app's formulas refer to it, so leave its name alone.

---

## Step 2 — New Request screen (`frmNew`)

### 2a. Remove the software and hardware fields
1. Select **frmNew** and click **Edit fields**.
2. Remove these seven fields (hover each one, then **⋯ › Remove**): **SoftwareName**, **CurrentVersion**, **NewVersion**, **HardwareMake**, **HardwareModel**, **SerialNumbers**, **NewSerialNumbers**.

### 2b. Add the Scope card
1. Still in **Edit fields**, click **+ Add field**, tick **ScopeItems**, and click **Add**.
2. **Placement:** drag it to just after **Location**:

   > … Location · **ScopeItems** · AffectedSystems · Description …

3. Select the new card in the Tree view, open **Properties › Advanced**, and click **🔒 Unlock to change properties**.
4. **Rename the card** `crdScopeNew`.
5. Set on the **card**:

   | Property | Value |
   |---|---|
   | WidthFit | `false` |
   | Width | `frmNew.Width - 40` |
   | Required | `false` *(the Submit button checks the table itself, in 2g)* |
   | Update | see 2f. Set it **now**, before deleting the text box in step 6 |

6. **Clear out the card.** Expand `crdScopeNew` in the Tree view. Set **Update** first (2f), then delete the `ErrorMessage…` label, and then the `DataCardValue…` text box. Keep the `DataCardKey…` label and the `StarVisible…` star.
7. **The card's label** (`DataCardKey…`): **Text** = `"Scope: what is changing"` · **Size** `FormLabelSize` · **Height** `FormLabelHeight` · **Width** `Parent.Width - 48`.

> **A red error after deleting the text box** means something in the card still names it. Click the error, and set that property as shown in this step.

### 2c. The column headings
Select `crdScopeNew` and insert three **Text labels** into it. They take the card as their parent.

| # | Rename to | Text | Properties |
|---|---|---|---|
| 1 | `lblScopeHdrItemN` | `"Configuration item"` | X `34` · Y `DataCardKey`**N**`.Y + DataCardKey`**N**`.Height + 2` · Width `(Parent.Width - 100) * 0.3` · Height `20` |
| 2 | `lblScopeHdrBaseN` | `"Make / model / version (baseline)"` | X `lblScopeHdrItemN.X + lblScopeHdrItemN.Width + 6` · Y `lblScopeHdrItemN.Y` · Width `(Parent.Width - 100) * 0.35` · Height `20` |
| 3 | `lblScopeHdrChangeN` | `"What will differ"` | X `lblScopeHdrBaseN.X + lblScopeHdrBaseN.Width + 6` · Y `lblScopeHdrItemN.Y` · Width `(Parent.Width - 100) * 0.35` · Height `20` |

- Replace `DataCardKey`**N** with the card's own label name, e.g. `DataCardKey27`.
- On all three, set **Size** `10`, **FontWeight** `FontWeight.Semibold` and **Color** `RGBA(0,0,0,0.6)`.

### 2d. The table (`galScopeNew`)
1. Select `crdScopeNew`, then **+ Insert › Blank vertical gallery**. Rename it `galScopeNew`.
2. Set:

   | Property | Value |
   |---|---|
   | Items | `ForAll(Sequence(CountRows(colScopeNew)), Patch(Index(colScopeNew, Value), {No: Value}))` |
   | X / Y | `0` / `lblScopeHdrItemN.Y + lblScopeHdrItemN.Height + 2` |
   | Width | `Parent.Width - 24` |
   | Height | `Min(CountRows(colScopeNew), 8) * Self.TemplateSize` |
   | TemplateSize | `40` |
   | TemplatePadding | `0` |
   | ShowScrollbar | `CountRows(colScopeNew) > 8` |

   **Items** numbers the rows 1, 2, 3 and so on. The table grows as rows are added, and scrolls after 8.

3. Click the first row of **galScopeNew** so its template is selected (pencil icon ✎), and insert:

   | # | Insert | Rename to | Properties |
   |---|---|---|---|
   | 1 | Text label | `lblScopeNoN` | Text: `ThisItem.No` · X `0` · Y `4` · Width `30` · Height `32` · Align `Align.Center` · Size `FormValueSize` |
   | 2 | Text input | `txtScopeItemN` | Default: `ThisItem.Item` · HintText: `"e.g. Core switch 1, Adobe Acrobat Pro"` · X `34` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.3` · Height `32` · Size `FormValueSize` · OnChange: see below |
   | 3 | Text input | `txtScopeBaseN` | Default: `ThisItem.Baseline` · HintText: `"Make, model, version, S/N"` · X `txtScopeItemN.X + txtScopeItemN.Width + 6` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.35` · Height `32` · Size `FormValueSize` · OnChange: see below |
   | 4 | Text input | `txtScopeChangeN` | Default: `ThisItem.Change` · HintText: `"e.g. IOS-XE 17.9.5, new S/N"` · X `txtScopeBaseN.X + txtScopeBaseN.Width + 6` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.35` · Height `32` · Size `FormValueSize` · OnChange: see below |
   | 5 | Icons › Trash | `icoScopeDelN` | X `Parent.TemplateWidth - 34` · Y `8` · Width `24` · Height `24` · Color `RGBA(0,0,0,0.5)` · Tooltip `"Remove this row"` · Visible: `CountRows(colScopeNew) > 1` · OnSelect: `Remove(colScopeNew, LookUp(colScopeNew, Id = ThisItem.Id))` |

   **OnChange** on each text input keeps its row up to date when rows are added or removed. Use the matching field: `Item`, `Baseline` or `Change`:
   ```powerfx
   Patch(colScopeNew, LookUp(colScopeNew, Id = ThisItem.Id), {Item: Self.Text})
   ```

   The trash icon is hidden while there's only one row, so the table never disappears.

### 2e. The "+ Add row" button
Select `crdScopeNew` (not the gallery) and insert a **Button**:

| Rename to | Properties |
|---|---|
| `btnAddScopeN` | Text: `"+ Add row"` · X `34` · Y `galScopeNew.Y + galScopeNew.Height + 4` · Width `120` · Height `30` · Fill: `Color.White` · Color: `ColorValue("#1E3A6B")` · BorderColor: `ColorValue("#1E3A6B")` · Size `10` · OnSelect: see below |

```powerfx
Collect(colScopeNew, {Id: GUID(), Item: "", Baseline: "", Change: ""})
```

Then set the **card**'s **Height** so it fits the table and the button:
```powerfx
btnAddScopeN.Y + btnAddScopeN.Height + 8
```

### 2f. Save the table (`crdScopeNew` › Update)
Saves the rows that have anything in them, as text. Empty rows are left out, and an empty table saves nothing:
```powerfx
With({rows: Filter(
        ForAll(galScopeNew.AllItems,
            {Item: Trim(txtScopeItemN.Text), Baseline: Trim(txtScopeBaseN.Text), Change: Trim(txtScopeChangeN.Text)}),
        !IsBlank(Item) || !IsBlank(Baseline) || !IsBlank(Change))},
    If(IsEmpty(rows), Blank(), JSON(rows, JSONFormat.Compact)))
```
It reads the text boxes directly, so text typed into the last box just before **Submit** is saved too.

### 2g. Start each new request with one empty row, and check it on Submit
1. **`btnNew` › OnSelect** (BoardScreen): add this line just **before** `Navigate(NewScreen, …)`:
   ```powerfx
   ClearCollect(colScopeNew, {Id: GUID(), Item: "", Baseline: "", Change: ""});
   ```
   If anything else opens NewScreen (for example a button on the Schedule screen), add the same line there.

2. **`btnSubmit` › OnSelect:** add these two checks just **before** the `!frmNew.Valid` line:
   ```powerfx
       IsEmpty(Filter(galScopeNew.AllItems, !IsBlank(Trim(txtScopeItemN.Text)))),
           Notify("Add at least one configuration item under Scope.", NotificationType.Error),
       !IsEmpty(Filter(galScopeNew.AllItems, IsBlank(Trim(txtScopeItemN.Text)) &&
           (!IsBlank(Trim(txtScopeBaseN.Text)) || !IsBlank(Trim(txtScopeChangeN.Text))))),
           Notify("Every Scope row needs a configuration item.", NotificationType.Error),
   ```

### 2h. Other components / PPS / interfaces
On the **AffectedSystems card**:

| What | Value |
|---|---|
| Card › Required | `false` |
| Label (`DataCardKey…`) › Text | `"Other components / PPS / interfaces"` |
| Text box › HintText | `"Optional: connected systems, PPS, interfaces"` |

**Check:** press **F5** on BoardScreen, click **+ Request a New Change**, and scroll to Scope. You should see one numbered row with three empty boxes and **+ Add row** underneath. Add two rows, type in the second, remove the first: the numbers go 1, 2 and the typed text stays.

---

## Step 3 — Detail screen (`frmDetail`)

The detail screen works the same way, with its own collection (`colScopeDetail`) and its own control names ending in **D**.

### 3a. Remove the old fields, add the Scope card
1. **Edit fields:** remove the same seven fields as in 2a.
2. **+ Add field › ScopeItems**, and drag it to just after **Location**.
3. **Unlock** the card and **rename** it `crdScopeDetail`.
4. Set on the **card**:

   | Property | Value |
   |---|---|
   | WidthFit | `false` |
   | Width | `frmDetail.Width - 40` |
   | Required | `false` |
   | DisplayMode | `If(varCR.Stage.Value in ["Requested", "Implementation"], DisplayMode.Edit, DisplayMode.View)` |
   | Update | as in 2f, with the **D** names (below). Set it before deleting the text box |

   **DisplayMode** keeps the table editable while the request is in *Requested*, and again in *Implementation*, so the implementer can correct it to what was actually installed. This is the same rule the software and hardware fields had.

5. Delete the `ErrorMessage…` label and the `DataCardValue…` text box, as in 2b step 6.
6. Set the card's label as in 2b step 7.

**`crdScopeDetail` › Update:**
```powerfx
With({rows: Filter(
        ForAll(galScopeDetail.AllItems,
            {Item: Trim(txtScopeItemD.Text), Baseline: Trim(txtScopeBaseD.Text), Change: Trim(txtScopeChangeD.Text)}),
        !IsBlank(Item) || !IsBlank(Baseline) || !IsBlank(Change))},
    If(IsEmpty(rows), Blank(), JSON(rows, JSONFormat.Compact)))
```

### 3b. Headings, table and button
Build them exactly as in 2c, 2d and 2e, with these names and changes:

| New Request (Step 2) | Detail screen |
|---|---|
| `lblScopeHdrItemN` · `lblScopeHdrBaseN` · `lblScopeHdrChangeN` | `lblScopeHdrItemD` · `lblScopeHdrBaseD` · `lblScopeHdrChangeD` |
| `galScopeNew` | `galScopeDetail` |
| `colScopeNew` (everywhere: Items, Height, ShowScrollbar, OnChange, trash icon, button) | `colScopeDetail` |
| `lblScopeNoN` · `txtScopeItemN` · `txtScopeBaseN` · `txtScopeChangeN` · `icoScopeDelN` | `lblScopeNoD` · `txtScopeItemD` · `txtScopeBaseD` · `txtScopeChangeD` · `icoScopeDelD` |
| `btnAddScopeN` | `btnAddScopeD` |

**Plus, so the table is read-only outside Requested and Implementation:**

| Control | Property | Value |
|---|---|---|
| `txtScopeItemD`, `txtScopeBaseD`, `txtScopeChangeD` | DisplayMode | `crdScopeDetail.DisplayMode` |
| `icoScopeDelD` | Visible | `CountRows(colScopeDetail) > 1 && crdScopeDetail.DisplayMode = DisplayMode.Edit` |
| `btnAddScopeD` | Visible | `crdScopeDetail.DisplayMode = DisplayMode.Edit` |
| `crdScopeDetail` | Height | `galScopeDetail.Y + galScopeDetail.Height + If(btnAddScopeD.Visible, 42, 8)` |

### 3c. Load the rows when a request opens (`DetailScreen` › OnVisible)
Add this to the **end** of **DetailScreen › OnVisible**, after the `Set(varNoteTab, …)` line (put a `;` at the end of that line first):
```powerfx
ClearCollect(colScopeDetail,
    ForAll(Table(ParseJSON(Coalesce(varCR.ScopeItems, "[]"))),
        {Id: GUID(),
         Item:     Text(ThisRecord.Value.Item),
         Baseline: Text(ThisRecord.Value.Baseline),
         Change:   Text(ThisRecord.Value.Change)}));
If(IsEmpty(colScopeDetail), Collect(colScopeDetail, {Id: GUID(), Item: "", Baseline: "", Change: ""}))
```
A request with no rows yet, such as an older one, shows one empty row.

> **If OnVisible has the CMDB link code** from the CMDB tasker guide (Step 5a), add these lines after all of it.

### 3d. Require the table before a request leaves Requested (`frmDetail` › OnSuccess)
In the `"advance"` section, add this rule as the **first** check, just after `If(`:
```powerfx
                cur.Name = "Requested" && IsBlank(varCR.ScopeItems),
                    Notify("Add at least one configuration item under Scope before moving on.", NotificationType.Error),
```
This catches older requests submitted before the table existed.

### 3e. Other components / PPS / interfaces
On the detail screen's **AffectedSystems card**, set the label's **Text** = `"Other components / PPS / interfaces"`. Keep its **Visible** rule. Set its **Required** = `false` if it isn't already.

**Check:** open a request in *Requested*. The table shows its rows, and you can add, change and remove rows and **Save changes**. Open a request in *Change Advisory Board*: the table is read-only, with no trash icons or **+ Add row**.

---

## Step 4 — Change log (Part 5)
In the change-log formula at the very start of **`frmDetail` › OnSuccess**:

1. **Delete** these seven lines from the `Table(…)`: *Software name*, *Current version*, *New version*, *Make*, *Model*, *Serial numbers* and *New serial numbers*.
2. **Replace** the *Affected systems* line with these two lines:
   ```powerfx
                       {f: "Other components / PPS / interfaces", a: o.AffectedSystems, b: n.AffectedSystems, big: false},
                       {f: "Scope",                  a: o.ScopeItems,                         b: n.ScopeItems,                         big: true},
   ```

Any edit to the table then shows in History as *✎ Scope updated*, without repeating the rows.

---

## Step 5 — New-request email (build guide 8a)
Open **Change Request – New request notifications**.

1. **Scope rows.** Add a **Select** (under *Data Operation*) just **before** the `EmailBody` Compose. Rename it `Scope rows`, and click the **Map** switch so it takes a single text value (*text mode*):
   - **From** *(expression)*:
     ```
     if(empty(triggerOutputs()?['body/ScopeItems']), json('[]'), json(triggerOutputs()?['body/ScopeItems']))
     ```
   - **Map** *(expression)*:
     ```
     concat('<tr><td>', coalesce(item()?['Item'], ''), '</td><td>', coalesce(item()?['Baseline'], ''), '</td><td>', coalesce(item()?['Change'], ''), '</td></tr>')
     ```
2. **`EmailBody`:** replace the *Affected systems* row with these two rows:
   ```html
   <tr><td valign="top"><b>Scope</b></td><td><table cellpadding="4" border="1" style="border-collapse:collapse;font-size:13px"><tr><th align="left">Configuration item</th><th align="left">Make / model / version (baseline)</th><th align="left">What will differ</th></tr>@{join(body('Scope_rows'), '')}</table></td></tr>
   <tr><td><b>Other components / PPS / interfaces</b></td><td>@{triggerOutputs()?['body/AffectedSystems']}</td></tr>
   ```
3. **Save.**

---

## Step 6 — CMDB tasker email ([CMDB-Tasker-Flow-Guide.md](CMDB-Tasker-Flow-Guide.md), Step 3)
Open **Change Request – CMDB tasker**.

1. **Scope rows.** Add a **Select** just **before** `CIDetails`, rename it `Scope rows`, and switch **Map** to text mode:
   - **From** *(expression)*:
     ```
     if(empty(body('Get_item')?['ScopeItems']), json('[]'), json(body('Get_item')?['ScopeItems']))
     ```
   - **Map** *(expression)*:
     ```
     concat('<tr><td>', coalesce(item()?['Item'], ''), '</td><td>', coalesce(item()?['Baseline'], ''), '</td><td>', coalesce(item()?['Change'], ''), '</td></tr>')
     ```
2. **`CIDetails`:** delete the expression in **Inputs**, and paste this instead as **plain text** (not as an expression):
   ```html
   <tr><td valign="top"><b>Scope</b></td><td><table cellpadding="4" border="1" style="border-collapse:collapse;font-size:13px"><tr><th align="left">Configuration item</th><th align="left">Make / model / version (baseline)</th><th align="left">What will differ</th></tr>@{join(body('Scope_rows'), '')}</table></td></tr>
   ```
3. **`TaskerBody`:** change the label of the *Affected systems* row to **Other components / PPS / interfaces**:
   ```html
   <tr><td><b>Other components / PPS / interfaces</b></td><td>@{body('Get_item')?['AffectedSystems']}</td></tr>
   ```
4. **Save.**

The tasker still goes to the HW managers for Hardware, the SW managers for Software, and both for Network. Only the details in the email change.

---

## Step 7 — Archive PDF ([Change-Archive-Guide.md](Change-Archive-Guide.md), Step 3)
Make these changes in **Change Request – Archive on close**, and in the manual copy if you have one.

1. **Scope list.** Add a **Compose** just **before** `Fields`, rename it `Scope list`, and paste this as an **expression**:
   ```
   if(empty(body('Get_item')?['ScopeItems']), json('[]'), json(body('Get_item')?['ScopeItems']))
   ```
2. **Scope rows.** Add a **Select** after it, rename it `Scope rows`, and switch **Map** to text mode:
   - **From** *(expression)*: `range(0, length(outputs('Scope_list')))`
   - **Map** *(expression)*. One numbered table row per item, with `&`, `<` and `>` made safe for the page:
     ```
     concat('<tr><td class="v">', add(item(), 1), '</td><td class="v">', replace(replace(replace(coalesce(outputs('Scope_list')[item()]?['Item'], ''), '&', '&amp;'), '<', '&lt;'), '>', '&gt;'), '</td><td class="v">', replace(replace(replace(coalesce(outputs('Scope_list')[item()]?['Baseline'], ''), '&', '&amp;'), '<', '&lt;'), '>', '&gt;'), '</td><td class="v">', replace(replace(replace(coalesce(outputs('Scope_list')[item()]?['Change'], ''), '&', '&amp;'), '<', '&lt;'), '>', '&gt;'), '</td></tr>')
     ```
3. **`Fields`:** if you did Part 6h, delete its seven lines (`SoftwareName` to `NewSerialNumbers`) and keep `CMDBUpdated`. If you didn't, add the `CMDBUpdated` line before `"Generated"`:
   ```json
     "CMDBUpdated": "@{if(equals(body('Get_item')?['CMDBUpdated'], true), 'Yes', 'No')}",
   ```
4. **`Report HTML`:**
   - In the *Request* table, change the label **Affected systems** to **Other components / PPS / interfaces**.
   - If you did Part 6h, delete its *Configuration items* section.
   - Add this section just **before** `<h2>Technical Review Board</h2>`:
     ```html
     <h2>Scope</h2>
     <table>
     <tr><td class="l">#</td><td class="l">Configuration item</td><td class="l">Make / model / version (baseline)</td><td class="l">What will differ</td></tr>
     @{if(empty(body('Scope_rows')), '<tr><td class="v" colspan="4">—</td></tr>', join(body('Scope_rows'), ''))}
     <tr><td class="l" colspan="2">CMDB updated</td><td class="v" colspan="2">@{outputs('Fields')?['CMDBUpdated']}</td></tr>
     </table>
     ```
5. **Save.**

The flow now runs: … → Assignee names → History rows → **Scope list → Scope rows** → Fields → Report HTML → …

---

## Step 8 — CM-3 form flow ([CR-Form/CR-Form-Flow-Guide.md](CR-Form/CR-Form-Flow-Guide.md))
The template, the Office Script and the Option A page in the `CR-Form` folder already have the change:

| File | What changed |
|---|---|
| [CR-Template.docx](CR-Form/CR-Template.docx) | Section 4 has **one** item row, `{{Scope.No}} · {{Scope.Item}} · {{Scope.Baseline}} · {{Scope.Change}}`, in place of the two fixed rows |
| [Fill-CR-Template.ts](CR-Form/Fill-CR-Template.ts) | Repeats that row once per item and numbers the rows |
| [CR-Form-Report.html](CR-Form/CR-Form-Report.html) | *(Option A)* Section 4 reads its rows from a `Scope rows` step |
| [Build-CRTemplatePlaceholders.ps1](CR-Form/Build-CRTemplatePlaceholders.ps1) | Builds the same one-row section 4 if the official template is rebuilt |

### 8a. Upload the new template and script
*Skip this if you use Option A.*
1. In **Documents › Change Templates**, upload the new **CR-Template.docx** and choose **Replace** when asked.
2. Open **CR Form Generator.xlsx** in Excel for the web, **Automate**, open **Fill CR template**, select everything in the code editor, delete it, paste in the whole of the new [Fill-CR-Template.ts](CR-Form/Fill-CR-Template.ts), and click **Save script**.

### 8b. Scope list (after `Old forms`)
Add a **Compose** at the end of the 4b actions, rename it `Scope list`, and paste this as an **expression**:
```
if(empty(body('Get_item')?['ScopeItems']), json('[{"Item": "N/A"}]'), json(body('Get_item')?['ScopeItems']))
```
A request with no rows shows one row saying *N/A*, as row 2 did before.

### 8c. Values
In **`Values`**, delete the six lines from `"CI1Name"` to `"CI2Change"`, and put this line in their place, just before `"OtherScope"`:
```json
  "Scope": "@{outputs('Scope_list')}",
```
This passes the rows to the script as text. Leave `"OtherScope"` as it is: it already reads AffectedSystems.

### 8d. Option A only: Scope rows and the new page
*Skip this if you use the Word form.*
1. Add a **Select** just **after** `Values`, rename it `Scope rows`, and switch **Map** to text mode:
   - **From** *(expression)*: `range(0, length(outputs('Scope_list')))`
   - **Map** *(expression)*:
     ```
     concat('<tr style="height:0.29in"><td class="val c">', add(item(), 1), '</td><td class="val">', replace(replace(replace(replace(coalesce(outputs('Scope_list')[item()]?['Item'], ''), '&', '&amp;'), '<', '&lt;'), '>', '&gt;'), decodeUriComponent('%0A'), '<br>'), '</td><td class="val">', replace(replace(replace(replace(coalesce(outputs('Scope_list')[item()]?['Baseline'], ''), '&', '&amp;'), '<', '&lt;'), '>', '&gt;'), decodeUriComponent('%0A'), '<br>'), '</td><td class="val">', replace(replace(replace(replace(coalesce(outputs('Scope_list')[item()]?['Change'], ''), '&', '&amp;'), '<', '&lt;'), '>', '&gt;'), decodeUriComponent('%0A'), '<br>'), '</td></tr>')
     ```
2. **`Report HTML`:** select everything in **Inputs**, delete it, and paste in the whole of the new [CR-Form-Report.html](CR-Form/CR-Form-Report.html).

**Save.** The flow now runs: … → Form name → Old forms → **Scope list** → Values → Get template → Run script → … (Option A: … → Values → **Scope rows** → Report HTML → …)

### 8e. Test the script (2 minutes)
*Word form only.* In the **TEST – CR form script** flow from the guide's Step 3 (build it again if you deleted it), set **valuesJson** to:
```json
{"CRNumber": "CR-TEST-002", "Scope": "[{\"Item\": \"First\", \"Baseline\": \"A\", \"Change\": \"B\"}, {\"Item\": \"Second\"}, {\"Item\": \"Third\"}]"}
```
Run it and open the file. Section 4 should show three rows numbered 1 to 3: *First* with *A* and *B*, then *Second* and *Third*.

---

## Step 9 — Existing requests and the old columns

### 9a. Copy open requests into the table
Requests already past *Requested* keep their old software and hardware values in SharePoint, but the app no longer shows them. For each open request (not yet *Close*) that has them:
1. In the **Change Requests** list, click **+ Add column › Show/hide columns**, tick the seven old columns, and click **Apply**. Filter **Stage** to hide *Close*.
2. For each request with values, note them. Then in the app, open the request and add the rows:
   - **Software:** Configuration item = software name · Baseline = current version · What will differ = new version
   - **Hardware:** one row per device. Configuration item = what it is, e.g. *Core switch 1* · Baseline = make, model and S/N · What will differ = the replacement S/N, if any
3. The table can only be edited in *Requested* and *Implementation*. For a request at another stage, a CM adds the rows the next time it reaches Implementation, before the CMDB tasker goes out.

Closed requests don't need copying: their archive PDF already has the old details.

### 9b. Delete the old columns (later, optional)
Once no open request needs them, you can delete the seven old columns from the list (**column header › Column settings › Edit › Delete**). Deleting a column deletes its data for every request, so wait until you're sure. Then refresh **Change Requests** in Power Apps Studio and check the **App checker** shows no errors.

New lists built with [Provision-ChangeRequestLists.ps1](Provision-ChangeRequestLists.ps1) already get **ScopeItems** and not the old columns.

---

## Step 10 — Tests

| # | Do this | Expect |
|---|---|---|
| 1 | Click **+ Request a New Change** | Scope shows one numbered empty row and **+ Add row**; no software or hardware fields for any category |
| 2 | Click **+ Add row** twice, type in rows 2 and 3, delete row 1 | Two rows, numbered 1 and 2, with the typed text kept |
| 3 | Submit with the Scope table empty | *Add at least one configuration item under Scope* |
| 4 | Fill only the Baseline box of a row and Submit | *Every Scope row needs a configuration item* |
| 5 | Submit with three rows and one extra empty row | Submitted. In SharePoint, **ScopeItems** holds the three rows only |
| 6 | Leave *Other components / PPS / interfaces* empty and submit | Submitted; it's optional |
| 7 | Check the new-request email | A Scope table with the three rows, and the *Other components / PPS / interfaces* line |
| 8 | Open the request (in *Requested*) | The three rows show and can be edited; **Save changes** saves them |
| 9 | Change a row and **Save changes** | History shows *✎ Scope updated* |
| 10 | Move the request to the CAB | The table is read-only; no trash icons or **+ Add row** |
| 11 | Approve it at CAB and Move | The CM-3 form has the three rows in section 4, numbered 1–3, and *Other components / PPS / interfaces in scope* filled (or *None*) |
| 12 | Take it to Implementation | The table is editable again; the implementer can add a row and save |
| 13 | Click **✔ Completed** | The CMDB tasker email has the Scope table |
| 14 | Close it and open the archive PDF | A *Scope* section with the rows and *CMDB updated* |
| 15 | Open an older request in *Requested* that was submitted before this update, and click **Move** | *Add at least one configuration item under Scope before moving on* until a row is added |
| 16 | A request with 12 rows | The table shows 8 rows and scrolls; the CM-3 form has all 12 |

---

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| *Name isn't valid: colScopeNew* (or `colScopeDetail`) | The collection is only created when a request is opened, so Studio doesn't know it yet | Press **F5** and open a request (or click **+ Request a New Change**) once. The error clears |
| The table is empty on New Request | `btnNew` doesn't create the first row | Add the `ClearCollect(colScopeNew, …)` line to `btnNew` › OnSelect (2g), before `Navigate` |
| Typed text disappears when a row is added or removed | The text boxes' **OnChange** isn't set, or names the wrong field | Set OnChange on all three boxes (2d) with `Item`, `Baseline` and `Change` respectively |
| A red error on the card after deleting the text box | A property still names the deleted `DataCardValue…` | Click the error. Usually it's **Update** (2f) or the error label's **Y**: delete the error label too |
| The card overlaps the next field, or leaves a gap | The card's **Height** isn't set | Set **Height** as in 2e (New Request) or 3b (detail screen) |
| **ScopeItems** stays empty after Submit | The card's **Update** doesn't name `galScopeNew` and its text boxes | Check the names in 2f match the controls exactly |
| *ParseJSON* error when a request opens | **ScopeItems** has text that isn't a list of rows, for example typed straight into SharePoint | Clear the value in SharePoint and add the rows in the app |
| The detail table is editable at every stage | The text boxes' **DisplayMode** isn't set | Set it to `crdScopeDetail.DisplayMode` (3b) |
| Emails or the archive show no rows | The flow's **From** doesn't read ScopeItems | Open **Get item** (or the trigger) › **Show raw outputs**, check `ScopeItems` is there, and compare with the From expression |
| *The template language function 'json' expects…* in a flow | ScopeItems has something that isn't valid JSON | Check the value in SharePoint; it should start with `[` |
| The CM-3 form still shows `{{CI1Name}}` | The old template is still in **Change Templates** | Upload the new **CR-Template.docx** with **Replace** (8a) |
| The CM-3 form shows `{{Scope.Item}}` | The old script is still saved | Paste the new **Fill-CR-Template.ts** into **Fill CR template** and save (8a) |
| Section 4 has one blank row | **Values** has no `"Scope"` line, or **Scope list** is missing | Check 8b and 8c. In the run, **Values** should show `"Scope": "[{…}]"` |
| *(Option A)* Section 4 is empty, or shows `body('Scope_rows')` | **Scope rows** is missing or named differently, or the old Report HTML is still pasted | Check the Select is named exactly `Scope rows`, and paste the new CR-Form-Report.html again (8d) |
