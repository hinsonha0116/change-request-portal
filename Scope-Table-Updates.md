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

**How it's laid out.** Power Apps doesn't allow a gallery inside a form card, so the table can't sit in the form itself. Instead:
- **In the form,** the Scope card shows a numbered summary of the rows and an **Edit scope** button.
- **Edit scope** opens a **panel** on top of the screen with the editable table: one row per item, a trash icon on each row, **+ Add row** and **Done**. The panel sits on the screen, not in the form, so it works however far the form is scrolled.
- The rows are kept in a collection, `colScopeNew`, which the card saves to **ScopeItems** on Submit.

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
   | Required | `false` *(the Submit button checks the rows itself, in 2g)* |
   | Update | see 2f. Set it **now**, before deleting the text box in step 6 |

6. **Clear out the card.** Expand `crdScopeNew` in the Tree view. Set **Update** first (2f), then delete the `ErrorMessage…` label, and then the `DataCardValue…` text box. Keep the `DataCardKey…` label and the `StarVisible…` star.
7. **The card's label** (`DataCardKey…`): **Text** = `"Scope: what is changing"` · **Size** `FormLabelSize` · **Height** `FormLabelHeight` · **Width** `Parent.Width - 48`.

> **A red error after deleting the text box** means something in the card still names it. Click the error, and set that property as shown in this step.

### 2c. The summary and the Edit scope button (in the card)
**First, create the collection.** Power Apps works out a collection's columns from the formula that creates it, so do this before anything else names `colScopeNew`. Otherwise the formulas below show *Baseline*, *Change* and *Trim* as not recognized. On **BoardScreen**, open **`btnNew` › OnSelect** and add these lines just **before** `Navigate(NewScreen, …)`:
```powerfx
ClearCollect(colScopeNew, {Id: GUID(), No: 1, Item: "", Baseline: "", Change: ""});
Set(varScopeOpenN, false);
```
If anything else opens NewScreen (for example a button on the Schedule screen), add the same lines there. They also start each new request with one empty row and the panel closed.

Then select `crdScopeNew` and insert a **Text label** and a **Button**. They take the card as their parent. In the formulas, replace `DataCardKey`**N** with the card's own label name, e.g. `DataCardKey27`.

| # | Insert | Rename to | Properties |
|---|---|---|---|
| 1 | Text label | `lblScopeSummaryN` | Text: see below · X `DataCardKey`**N**`.X` · Y `DataCardKey`**N**`.Y + DataCardKey`**N**`.Height + 4` · Width `Parent.Width - 48` · **AutoHeight** `true` · Size `FormValueSize` |
| 2 | Button | `btnEditScopeN` | Text: `"✎ Edit scope"` · X `lblScopeSummaryN.X` · Y `lblScopeSummaryN.Y + lblScopeSummaryN.Height + 6` · Width `140` · Height `32` · Fill `Color.White` · Color `ColorValue("#1E3A6B")` · BorderColor `ColorValue("#1E3A6B")` · Size `10` · OnSelect: `Set(varScopeOpenN, true)` |

**`lblScopeSummaryN` › Text.** One numbered line per row that has a configuration item:
```powerfx
With({r: Filter(colScopeNew, !IsBlank(Trim(Item)))},
    If(IsEmpty(r),
        "No configuration items yet. Click Edit scope to add them.",
        Concat(
            ForAll(Sequence(CountRows(r)),
                With({x: Index(r, Value)},
                    Value & ".  " & x.Item &
                    If(IsBlank(Trim(x.Baseline)), "", "  ·  " & x.Baseline) &
                    If(IsBlank(Trim(x.Change)), "", "  →  " & x.Change))),
            Value, Char(10))))
```

Then set the **card**'s **Height** so it fits the summary and the button:
```powerfx
btnEditScopeN.Y + btnEditScopeN.Height + 8
```

### 2d. The panel (on the screen, not in the form)
1. Click **NewScreen** in the Tree view, so nothing in the form is selected.
2. **+ Insert › Layout › Container.** Rename it `conScopeN` and set:

   | Property | Value |
   |---|---|
   | X / Y | `0` / `0` |
   | Width / Height | `Parent.Width` / `Parent.Height` |
   | Visible | `varScopeOpenN` |
   | Fill | `RGBA(0, 0, 0, 0.4)` |

3. **Bring it to the front:** with `conScopeN` selected, **⋯ › Reorder › Bring to front**. In the Tree view it should be at the **top** of NewScreen's list, above `frmNew`.
4. **Block clicks to the form behind it.** Select `conScopeN` and insert a **Rectangle** into it. Rename it `recScopeDimN` and set X `0` · Y `0` · Width `Parent.Width` · Height `Parent.Height` · Fill `RGBA(0, 0, 0, 0)`.
5. **The white box.** Select `conScopeN` again and insert another **Container** into it. Rename it `conScopeBoxN`, and set:

   | Property | Value |
   |---|---|
   | Width | `Min(Parent.Width - 80, 1100)` |
   | Height | `Min(Parent.Height - 80, 560)` |
   | X | `(Parent.Width - Self.Width) / 2` |
   | Y | `(Parent.Height - Self.Height) / 2` |
   | Fill | `Color.White` |
   | DropShadow | `DropShadow.Bold` |

   It must be **below** `recScopeDimN` in the Tree view (that is, in front of it). If it isn't, select it and **⋯ › Reorder › Bring to front**.

### 2e. The table, inside the white box
Select `conScopeBoxN` before inserting each of these, so they go into the box.

**Title and headings:**

| # | Insert | Rename to | Properties |
|---|---|---|---|
| 1 | Text label | `lblScopeTitleN` | Text `"Scope: what is changing"` · X `20` · Y `14` · Width `Parent.Width - 40` · Height `30` · Size `14` · FontWeight `FontWeight.Semibold` |
| 2 | Text label | `lblScopeTipN` | Text `"One row per configuration item. Rows left empty are ignored."` · X `20` · Y `44` · Width `Parent.Width - 40` · Height `22` · Size `10` · Color `RGBA(0,0,0,0.6)` |
| 3 | Text label | `lblScopeHdrItemN` | Text `"Configuration item"` · X `galScopeNew.X + 34` · Y `74` · Width `(galScopeNew.TemplateWidth - 76) * 0.3` · Height `20` |
| 4 | Text label | `lblScopeHdrBaseN` | Text `"Make / model / version (baseline)"` · X `lblScopeHdrItemN.X + lblScopeHdrItemN.Width + 6` · Y `74` · Width `(galScopeNew.TemplateWidth - 76) * 0.35` · Height `20` |
| 5 | Text label | `lblScopeHdrChangeN` | Text `"What will differ"` · X `lblScopeHdrBaseN.X + lblScopeHdrBaseN.Width + 6` · Y `74` · Width `(galScopeNew.TemplateWidth - 76) * 0.35` · Height `20` |

On the three headings, set **Size** `10`, **FontWeight** `FontWeight.Semibold` and **Color** `RGBA(0,0,0,0.6)`. They show a red error until `galScopeNew` exists, which is expected.

**The gallery.** Select `conScopeBoxN`, then **+ Insert › Blank vertical gallery**. Rename it `galScopeNew` and set:

| Property | Value |
|---|---|
| Items | `colScopeNew` |
| X / Y | `20` / `96` |
| Width | `Parent.Width - 40` |
| Height | `Parent.Height - Self.Y - 64` |
| TemplateSize | `40` |
| TemplatePadding | `0` |
| ShowScrollbar | `true` |

**Items** is the collection itself, not a table built from it. That way, saving one box doesn't make the whole gallery redraw, which would take the cursor out of the box you just clicked and make you click twice. Each row's number is kept in the collection (`No`), and renumbered when a row is removed. The gallery fills the box, and scrolls when there are more rows than fit.

**The row.** Click the first row of **galScopeNew** so its template is selected (pencil icon ✎), and insert:

| # | Insert | Rename to | Properties |
|---|---|---|---|
| 1 | Text label | `lblScopeNoN` | Text: `ThisItem.No` · X `0` · Y `4` · Width `30` · Height `32` · Align `Align.Center` · Size `FormValueSize` |
| 2 | Text input | `txtScopeItemN` | Default: `ThisItem.Item` · HintText: `"e.g. Core switch 1, Adobe Acrobat Pro"` · X `34` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.3` · Height `32` · Size `FormValueSize` |
| 3 | Text input | `txtScopeBaseN` | Default: `ThisItem.Baseline` · HintText: `"Make, model, version, S/N"` · X `txtScopeItemN.X + txtScopeItemN.Width + 6` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.35` · Height `32` · Size `FormValueSize` |
| 4 | Text input | `txtScopeChangeN` | Default: `ThisItem.Change` · HintText: `"e.g. IOS-XE 17.9.5, new S/N"` · X `txtScopeBaseN.X + txtScopeBaseN.Width + 6` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.35` · Height `32` · Size `FormValueSize` |
| 5 | Icons › Trash | `icoScopeDelN` | X `Parent.TemplateWidth - 34` · Y `8` · Width `24` · Height `24` · Color `RGBA(0,0,0,0.5)` · Tooltip `"Remove this row"` · Visible: `CountRows(colScopeNew) > 1` · OnSelect: see below |

**The text boxes have no OnChange.** What's typed is copied into `colScopeNew` only when a button in the panel is clicked: **+ Add row**, **Done** or a trash icon. Saving on every change would make the gallery redraw each time you leave a box, taking the cursor out of the box you just clicked, so you'd have to click twice. If you added OnChange formulas earlier, delete them.

**`icoScopeDelN` › OnSelect.** Copies every row's boxes into the collection, removes this row, then renumbers the rest 1, 2, 3:
```powerfx
ForAll(galScopeNew.AllItems As r,
    Patch(colScopeNew, LookUp(colScopeNew, Id = r.Id),
        {Item: r.txtScopeItemN.Text, Baseline: r.txtScopeBaseN.Text, Change: r.txtScopeChangeN.Text}));
Remove(colScopeNew, LookUp(colScopeNew, Id = ThisItem.Id));
ClearCollect(colScopeTmp, ForAll(Sequence(CountRows(colScopeNew)), Patch(Index(colScopeNew, Value), {No: Value})));
ClearCollect(colScopeNew, colScopeTmp)
```

The trash icon is hidden while there's only one row, so the table never disappears.

**The buttons.** Select `conScopeBoxN` (not the gallery) and insert two **Buttons**:

| Rename to | Properties |
|---|---|
| `btnAddScopeN` | Text `"+ Add row"` · X `20` · Y `Parent.Height - 50` · Width `120` · Height `34` · Fill `Color.White` · Color `ColorValue("#1E3A6B")` · BorderColor `ColorValue("#1E3A6B")` · Size `10` · OnSelect: see below |
| `btnScopeDoneN` | Text `"Done"` · X `Parent.Width - 140` · Y `Parent.Height - 50` · Width `120` · Height `34` · Fill `ColorValue("#1E3A6B")` · Color `Color.White` · Size `10` · OnSelect: see below |

Both buttons first copy what's in **every** row's boxes into `colScopeNew`, then do their job. Adding a row redraws the gallery, and without the copy, what's been typed would be lost. **Done** is also what saves the rows for Submit: the panel covers the form, so it always has to be closed with Done first.

**`btnAddScopeN` › OnSelect:**
```powerfx
ForAll(galScopeNew.AllItems As r,
    Patch(colScopeNew, LookUp(colScopeNew, Id = r.Id),
        {Item: r.txtScopeItemN.Text, Baseline: r.txtScopeBaseN.Text, Change: r.txtScopeChangeN.Text}));
Collect(colScopeNew, {Id: GUID(), No: CountRows(colScopeNew) + 1, Item: "", Baseline: "", Change: ""})
```

**`btnScopeDoneN` › OnSelect:**
```powerfx
ForAll(galScopeNew.AllItems As r,
    Patch(colScopeNew, LookUp(colScopeNew, Id = r.Id),
        {Item: r.txtScopeItemN.Text, Baseline: r.txtScopeBaseN.Text, Change: r.txtScopeChangeN.Text}));
Set(varScopeOpenN, false)
```

### 2f. Save the rows (`crdScopeNew` › Update)
Saves the rows that have anything in them, as text. Empty rows are left out, and an empty table saves nothing:
```powerfx
With({rows: Filter(
        ForAll(colScopeNew, {Item: Trim(Item), Baseline: Trim(Baseline), Change: Trim(Change)}),
        !IsBlank(Item) || !IsBlank(Baseline) || !IsBlank(Change))},
    If(IsEmpty(rows), Blank(), JSON(rows, JSONFormat.Compact)))
```

### 2g. Start each new request with one empty row, and check it on Submit
1. **`btnNew` › OnSelect:** the `ClearCollect(colScopeNew, …)` and `Set(varScopeOpenN, false)` lines from the start of 2c. Check they're there.

2. **`btnSubmit` › OnSelect:** add these two checks just **before** the `!frmNew.Valid` line:
   ```powerfx
       IsEmpty(Filter(colScopeNew, !IsBlank(Trim(Item)))),
           Notify("Add at least one configuration item under Scope.", NotificationType.Error),
       !IsEmpty(Filter(colScopeNew, IsBlank(Trim(Item)) &&
           (!IsBlank(Trim(Baseline)) || !IsBlank(Trim(Change))))),
           Notify("Every Scope row needs a configuration item.", NotificationType.Error),
   ```

### 2h. Other components / PPS / interfaces
On the **AffectedSystems card**:

| What | Value |
|---|---|
| Card › Required | `false` |
| Label (`DataCardKey…`) › Text | `"Other components / PPS / interfaces"` |
| Text box › HintText | `"Optional: connected systems, PPS, interfaces"` |

**Check:** press **F5** on BoardScreen, click **+ Request a New Change**, and scroll to Scope. It says *No configuration items yet* with **✎ Edit scope** underneath.
1. Click **Edit scope**. The panel opens over the form with one numbered empty row.
2. Add two rows, type in rows 2 and 3, and remove row 1. The rows renumber 1 and 2, and the typed text stays.
3. Click **Done**. The card lists both rows, and grows to fit them.

---

## Step 3 — Detail screen (`frmDetail`)

The detail screen works the same way, with its own collection (`colScopeDetail`), its own variable (`varScopeOpenD`) and its own control names ending in **D**. **Once a request is submitted, only the CM team can change its Scope.** CMs can edit it at every stage until the request is closed. Everyone else, the requester and the implementer included, sees the rows but no **Edit scope** button.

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
   | DisplayMode | `If(IsCM && varCR.Stage.Value <> "Close", DisplayMode.Edit, DisplayMode.View)` |
   | Update | see below. Set it before deleting the text box |

   **DisplayMode** makes the table editable for the CM team (`IsCM`) at every stage except *Close*, and read-only for everyone else. If the requester or the implementer needs a row changed, for example to match what was actually installed, they ask a CM, or note it in a comment.

5. Delete the `ErrorMessage…` label and the `DataCardValue…` text box, as in 2b step 6.
6. Set the card's label as in 2b step 7.

**`crdScopeDetail` › Update:**
```powerfx
With({rows: Filter(
        ForAll(colScopeDetail, {Item: Trim(Item), Baseline: Trim(Baseline), Change: Trim(Change)}),
        !IsBlank(Item) || !IsBlank(Baseline) || !IsBlank(Change))},
    If(IsEmpty(rows), Blank(), JSON(rows, JSONFormat.Compact)))
```

### 3b. Summary, Edit scope button and panel
**Do 3c first**, so Power Apps knows `colScopeDetail`'s columns before anything below names it. Otherwise the formulas show *Baseline*, *Change* and *Trim* as not recognized.

**1. The summary (in the card).** Select `crdScopeDetail` and insert a **Text label**. It takes the card as its parent. Rename it `lblScopeSummaryD` and set: Text: see below · X `DataCardKey`**N**`.X` · Y `DataCardKey`**N**`.Y + DataCardKey`**N**`.Height + 4` · Width `Parent.Width - 48` · **AutoHeight** `true` · Size `FormValueSize`. Replace `DataCardKey`**N** with the card's own label name, e.g. `DataCardKey31`.

**`lblScopeSummaryD` › Text.** One numbered line per row that has a configuration item:
```powerfx
With({r: Filter(colScopeDetail, !IsBlank(Trim(Item)))},
    If(IsEmpty(r),
        If(btnEditScopeD.Visible,
            "No configuration items yet. Click Edit scope at the top to add them.",
            "None recorded."),
        Concat(
            ForAll(Sequence(CountRows(r)),
                With({x: Index(r, Value)},
                    Value & ".  " & x.Item &
                    If(IsBlank(Trim(x.Baseline)), "", "  ·  " & x.Baseline) &
                    If(IsBlank(Trim(x.Change)), "", "  →  " & x.Change))),
            Value, Char(10))))
```

**`crdScopeDetail` › Height.** Fits the summary:
```powerfx
lblScopeSummaryD.Y + lblScopeSummaryD.Height + 8
```

**The Edit scope button (on the screen, in the banner).** On the detail screen, a button inside the form card doesn't respond to clicks, so this one goes in the blue banner next to **Save Changes**. Click **DetailScreen** in the Tree view, so nothing in the form is selected, and insert a **Button**:

| Rename to | Properties |
|---|---|
| `btnEditScopeD` | Text `"✎ Edit scope"` · X `btnSave.X - 160` · Y `btnSave.Y` · Width `150` · Height `btnSave.Height` · Fill `Color.White` · Color `ColorValue("#1E3A6B")` · BorderColor `ColorValue("#1E3A6B")` · Size `10` · **Visible** `IsCM && varCR.Stage.Value <> "Close"` · OnSelect: `Set(varScopeOpenD, true)` |

- **Visible** shows **Edit scope** only to the CM team, and not once the request is closed: the same rule as the card's DisplayMode (3a).
- It must sit directly under **DetailScreen** in the Tree view, not inside the form. If the banner covers it, select it and **⋯ › Reorder › Bring to front**.

**2. The panel (on the screen, not in the form).**
1. Click **DetailScreen** in the Tree view, so nothing in the form is selected.
2. **+ Insert › Layout › Container.** Rename it `conScopeD` and set:

   | Property | Value |
   |---|---|
   | X / Y | `0` / `0` |
   | Width / Height | `Parent.Width` / `Parent.Height` |
   | Visible | `varScopeOpenD` |
   | Fill | `RGBA(0, 0, 0, 0.4)` |

3. **Bring it to the front:** with `conScopeD` selected, **⋯ › Reorder › Bring to front**. In the Tree view it must be at the **top** of DetailScreen's list, so it covers everything else on the screen, the action buttons and notes included, and **Edit scope** in the banner.
4. **Block clicks to the screen behind it.** Select `conScopeD` and insert a **Rectangle** into it. Rename it `recScopeDimD` and set X `0` · Y `0` · Width `Parent.Width` · Height `Parent.Height` · Fill `RGBA(0, 0, 0, 0)`.
5. **The white box.** Select `conScopeD` again and insert another **Container** into it. Rename it `conScopeBoxD`, and set:

   | Property | Value |
   |---|---|
   | Width | `Min(Parent.Width - 80, 1100)` |
   | Height | `Min(Parent.Height - 80, 560)` |
   | X | `(Parent.Width - Self.Width) / 2` |
   | Y | `(Parent.Height - Self.Height) / 2` |
   | Fill | `Color.White` |
   | DropShadow | `DropShadow.Bold` |

   It must be **below** `recScopeDimD` in the Tree view (that is, in front of it). If it isn't, select it and **⋯ › Reorder › Bring to front**.

**3. Title and headings.** Select `conScopeBoxD` before inserting each of these, so they go into the box:

| # | Insert | Rename to | Properties |
|---|---|---|---|
| 1 | Text label | `lblScopeTitleD` | Text `"Scope: what is changing"` · X `20` · Y `14` · Width `Parent.Width - 40` · Height `30` · Size `14` · FontWeight `FontWeight.Semibold` |
| 2 | Text label | `lblScopeTipD` | Text `"One row per configuration item. Rows left empty are ignored."` · X `20` · Y `44` · Width `Parent.Width - 40` · Height `22` · Size `10` · Color `RGBA(0,0,0,0.6)` |
| 3 | Text label | `lblScopeHdrItemD` | Text `"Configuration item"` · X `galScopeDetail.X + 34` · Y `74` · Width `(galScopeDetail.TemplateWidth - 76) * 0.3` · Height `20` |
| 4 | Text label | `lblScopeHdrBaseD` | Text `"Make / model / version (baseline)"` · X `lblScopeHdrItemD.X + lblScopeHdrItemD.Width + 6` · Y `74` · Width `(galScopeDetail.TemplateWidth - 76) * 0.35` · Height `20` |
| 5 | Text label | `lblScopeHdrChangeD` | Text `"What will differ"` · X `lblScopeHdrBaseD.X + lblScopeHdrBaseD.Width + 6` · Y `74` · Width `(galScopeDetail.TemplateWidth - 76) * 0.35` · Height `20` |

On the three headings, set **Size** `10`, **FontWeight** `FontWeight.Semibold` and **Color** `RGBA(0,0,0,0.6)`. They show a red error until `galScopeDetail` exists, which is expected.

**4. The gallery.** Select `conScopeBoxD`, then **+ Insert › Blank vertical gallery**. Rename it `galScopeDetail` and set:

| Property | Value |
|---|---|
| Items | `colScopeDetail` |
| X / Y | `20` / `96` |
| Width | `Parent.Width - 40` |
| Height | `Parent.Height - Self.Y - 64` |
| TemplateSize | `40` |
| TemplatePadding | `0` |
| ShowScrollbar | `true` |

**Items** is the collection itself, not a table built from it, so the gallery doesn't redraw while you move between boxes. Each row's number is kept in the collection (`No`).

> **To see the panel while you build it,** press **F5**, open a request as a CM, click **Edit scope**, then press **Esc**. The panel stays open in Studio. Close it afterwards with **Done** in preview.

**5. The row.** Click the first row of **galScopeDetail** so its template is selected (pencil icon ✎), or select `galScopeDetail` in the Tree view, and insert:

| # | Insert | Rename to | Properties |
|---|---|---|---|
| 1 | Text label | `lblScopeNoD` | Text: `ThisItem.No` · X `0` · Y `4` · Width `30` · Height `32` · Align `Align.Center` · Size `FormValueSize` |
| 2 | Text input | `txtScopeItemD` | Default: `ThisItem.Item` · HintText: `"e.g. Core switch 1, Adobe Acrobat Pro"` · X `34` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.3` · Height `32` · Size `FormValueSize` |
| 3 | Text input | `txtScopeBaseD` | Default: `ThisItem.Baseline` · HintText: `"Make, model, version, S/N"` · X `txtScopeItemD.X + txtScopeItemD.Width + 6` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.35` · Height `32` · Size `FormValueSize` |
| 4 | Text input | `txtScopeChangeD` | Default: `ThisItem.Change` · HintText: `"e.g. IOS-XE 17.9.5, new S/N"` · X `txtScopeBaseD.X + txtScopeBaseD.Width + 6` · Y `4` · Width `(Parent.TemplateWidth - 76) * 0.35` · Height `32` · Size `FormValueSize` |
| 5 | Icons › Trash | `icoScopeDelD` | X `Parent.TemplateWidth - 34` · Y `8` · Width `24` · Height `24` · Color `RGBA(0,0,0,0.5)` · Tooltip `"Remove this row"` · Visible: `CountRows(colScopeDetail) > 1` · OnSelect: see below |

Check that all five are indented under `galScopeDetail` in the Tree view.

**The text boxes have no OnChange.** What's typed is copied into `colScopeDetail` only when **+ Add row**, **Done** or a trash icon is clicked. Saving on every change would make the gallery redraw each time you leave a box, so you'd have to click twice to type.

**`icoScopeDelD` › OnSelect.** Copies every row's boxes into the collection, removes this row, then renumbers the rest 1, 2, 3:
```powerfx
ForAll(galScopeDetail.AllItems As r,
    Patch(colScopeDetail, LookUp(colScopeDetail, Id = r.Id),
        {Item: r.txtScopeItemD.Text, Baseline: r.txtScopeBaseD.Text, Change: r.txtScopeChangeD.Text}));
Remove(colScopeDetail, LookUp(colScopeDetail, Id = ThisItem.Id));
ClearCollect(colScopeTmp, ForAll(Sequence(CountRows(colScopeDetail)), Patch(Index(colScopeDetail, Value), {No: Value})));
ClearCollect(colScopeDetail, colScopeTmp)
```

The trash icon is hidden while there's only one row, so the table never disappears.

**6. The buttons.** Select `conScopeBoxD` (not the gallery) and insert two **Buttons**:

| Rename to | Properties |
|---|---|
| `btnAddScopeD` | Text `"+ Add row"` · X `20` · Y `Parent.Height - 50` · Width `120` · Height `34` · Fill `Color.White` · Color `ColorValue("#1E3A6B")` · BorderColor `ColorValue("#1E3A6B")` · Size `10` · OnSelect: see below |
| `btnScopeDoneD` | Text `"Done"` · X `Parent.Width - 140` · Y `Parent.Height - 50` · Width `120` · Height `34` · Fill `ColorValue("#1E3A6B")` · Color `Color.White` · Size `10` · OnSelect: see below |

Both buttons first copy what's in every row's boxes into `colScopeDetail`, then do their job. **Done** only closes the panel; the rows are saved to the request when you click **Save changes**.

**`btnAddScopeD` › OnSelect:**
```powerfx
ForAll(galScopeDetail.AllItems As r,
    Patch(colScopeDetail, LookUp(colScopeDetail, Id = r.Id),
        {Item: r.txtScopeItemD.Text, Baseline: r.txtScopeBaseD.Text, Change: r.txtScopeChangeD.Text}));
Collect(colScopeDetail, {Id: GUID(), No: CountRows(colScopeDetail) + 1, Item: "", Baseline: "", Change: ""})
```

**`btnScopeDoneD` › OnSelect:**
```powerfx
ForAll(galScopeDetail.AllItems As r,
    Patch(colScopeDetail, LookUp(colScopeDetail, Id = r.Id),
        {Item: r.txtScopeItemD.Text, Baseline: r.txtScopeBaseD.Text, Change: r.txtScopeChangeD.Text}));
Set(varScopeOpenD, false)
```

### 3c. Load the rows when a request opens (`DetailScreen` › OnVisible)
Add this to the **end** of **DetailScreen › OnVisible**, after the `Set(varNoteTab, …)` line (put a `;` at the end of that line first):
```powerfx
Set(varScopeOpenD, false);
With({t: Table(ParseJSON(Coalesce(varCR.ScopeItems, "[]")))},
    ClearCollect(colScopeDetail,
        ForAll(Sequence(CountRows(t)),
            With({v: Index(t, Value).Value},
                {Id: GUID(),
                 No:       Value,
                 Item:     Text(v.Item),
                 Baseline: Text(v.Baseline),
                 Change:   Text(v.Change)}))));
If(IsEmpty(colScopeDetail), Collect(colScopeDetail, {Id: GUID(), No: 1, Item: "", Baseline: "", Change: ""}))
```
A request with no rows yet, such as an older one, opens the panel with one empty row.

> **If OnVisible has the CMDB link code** from the CMDB tasker guide (Step 5a), add these lines after all of it.

### 3d. Require the table before a request leaves Requested (`frmDetail` › OnSuccess)
In the `"advance"` section, add this rule as the **first** check, just after `If(`:
```powerfx
                cur.Name = "Requested" && IsBlank(varCR.ScopeItems),
                    Notify("Add at least one configuration item under Scope before moving on.", NotificationType.Error),
```
This catches older requests submitted before the table existed. A CM adds the rows (**Edit scope**), saves, and moves it again.

### 3e. Other components / PPS / interfaces
On the detail screen's **AffectedSystems card**, set the label's **Text** = `"Other components / PPS / interfaces"`. Keep its **Visible** rule. Set its **Required** = `false` if it isn't already.

**Check:**
- **As a CM,** open a request at any stage before *Close*. The card lists its rows. **Edit scope** opens the panel, where you can add, change and remove rows. Click **Done**, then **Save changes**.
- **As someone who isn't on the CM team** (for example the requester), open the same request. The card lists the rows, with no **Edit scope** button, at every stage, *Requested* included.
- **As a CM,** open a closed request. No **Edit scope** button.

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
3. **`Fields`:** if it has the software and hardware lines from the old Part 6h (`SoftwareName`, `CurrentVersion`, `NewVersion`, `HardwareMake`, `HardwareModel`, `SerialNumbers`, `NewSerialNumbers`), delete those seven and keep `CMDBUpdated`. If it has none of them, add the `CMDBUpdated` line before `"Generated"`:
   ```json
     "CMDBUpdated": "@{if(equals(body('Get_item')?['CMDBUpdated'], true), 'Yes', 'No')}",
   ```
4. **`Report HTML`:**
   - In the *Request* table, change the label **Affected systems** to **Other components / PPS / interfaces**.
   - If it has a `<h2>Configuration items</h2>` section (also from the old Part 6h), delete that heading and its table.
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
3. Only the CM team can edit the table once a request is submitted, at any stage before *Close*, so a CM adds the rows. Do it before the CMDB tasker goes out.

Closed requests don't need copying: their archive PDF already has the old details.

### 9b. Delete the old columns (later, optional)
Once no open request needs them, you can delete the seven old columns from the list (**column header › Column settings › Edit › Delete**). Deleting a column deletes its data for every request, so wait until you're sure. Then refresh **Change Requests** in Power Apps Studio and check the **App checker** shows no errors.

New lists built with [Provision-ChangeRequestLists.ps1](Provision-ChangeRequestLists.ps1) already get **ScopeItems** and not the old columns.

---

## Step 10 — Tests

| # | Do this | Expect |
|---|---|---|
| 1 | Click **+ Request a New Change**, then **✎ Edit scope** | The card says *No configuration items yet*. The panel opens over the form with one numbered empty row. No software or hardware fields for any category |
| 2 | In the panel, click **+ Add row** twice, type in rows 2 and 3, delete row 1, and click **Done** | Two rows, numbered 1 and 2, with the typed text kept; the card lists both |
| 3 | Submit with the Scope table empty | *Add at least one configuration item under Scope* |
| 4 | Fill only the Baseline box of a row and Submit | *Every Scope row needs a configuration item* |
| 5 | Submit with three rows and one extra empty row | Submitted. In SharePoint, **ScopeItems** holds the three rows only |
| 6 | Leave *Other components / PPS / interfaces* empty and submit | Submitted; it's optional |
| 7 | Check the new-request email | A Scope table with the three rows, and the *Other components / PPS / interfaces* line |
| 8 | Open the request (in *Requested*) as the requester, then as a CM | Requester: the card lists the three rows, with no **Edit scope**. CM: **Edit scope** opens them for editing, and **Save changes** saves them |
| 9 | Change a row and **Save changes** | History shows *✎ Scope updated* |
| 10 | Move the request to the CAB | As a CM, **Edit scope** is still there. As anyone else, the card lists the rows with no button |
| 11 | Approve it at CAB and Move | The CM-3 form has the three rows in section 4, numbered 1–3, and *Other components / PPS / interfaces in scope* filled (or *None*) |
| 12 | Take it to Implementation | The implementer sees the rows but can't edit them; a CM can add a row and save |
| 13 | Click **✔ Completed** | The CMDB tasker email has the Scope table |
| 14 | Close it and open the archive PDF | A *Scope* section with the rows and *CMDB updated* |
| 15 | Open an older request in *Requested* that was submitted before this update, and click **Move** | *Add at least one configuration item under Scope before moving on* until a row is added |
| 16 | A request with 12 rows | The panel scrolls; the card lists all 12; the CM-3 form has all 12 |
| 17 | Scroll the form down, then click **Edit scope** | The panel opens centred on the screen, covering the form; the form behind it can't be clicked until **Done** |

---

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| *Name isn't valid: colScopeNew* (or `colScopeDetail`) | The collection is only created when a request is opened, so Studio doesn't know it yet | Press **F5** and open a request (or click **+ Request a New Change**) once. The error clears |
| *Baseline*, *Change* or *Trim* not recognized in the summary or the Update | The collection's first `ClearCollect` isn't built yet, so Power Apps only knows the columns other formulas mention | Add the `btnNew` lines from the start of 2c (or DetailScreen's OnVisible, 3c). The errors clear |
| The table is empty on New Request | `btnNew` doesn't create the first row | Add the `ClearCollect(colScopeNew, …)` line to `btnNew` › OnSelect (2g), before `Navigate` |
| Typed text disappears when a row is added or removed, or after **Done** | The button's `ForAll(galScopeNew.AllItems …)` part is missing, or names the wrong box for a field | Check **+ Add row**, **Done** and the trash icon against 2e: `Item` from `txtScopeItemN`, `Baseline` from `txtScopeBaseN`, `Change` from `txtScopeChangeN` |
| You have to click twice to type in a box | The text boxes have OnChange formulas, or **Items** isn't just `colScopeNew` | Delete the OnChange formulas, and set Items to `colScopeNew` (2e) |
| A red error on the card after deleting the text box | A property still names the deleted `DataCardValue…` | Click the error. Usually it's **Update** (2f) or the error label's **Y**: delete the error label too |
| The card overlaps the next field, or leaves a gap | The card's **Height** isn't set, or the summary label's **AutoHeight** is off | Set **Height** as in 2c (New Request) or 3b (detail screen), and **AutoHeight** `true` on the summary label |
| **ScopeItems** stays empty after Submit | The card's **Update** doesn't read `colScopeNew` | Check **Update** matches 2f exactly |
| *ParseJSON* error when a request opens | **ScopeItems** has text that isn't a list of rows, for example typed straight into SharePoint | Clear the value in SharePoint and add the rows in the app |
| **Edit scope** shows at every stage on the detail screen | Its **Visible** isn't set | Set it to `IsCM && varCR.Stage.Value <> "Close"` (3b) |
| **Edit scope** does nothing when clicked on the detail screen | The button is inside the form card, where clicks don't reach it | Delete it from the card and put it on the screen, in the banner next to **Save Changes** (3b) |
| A gallery inserted with the card selected lands on the screen, not in the card | Power Apps doesn't allow galleries inside form cards | That's expected: the gallery goes in the panel's white box (2e), not in the card |
| The panel opens behind the form, or parts of the screen show on top of it | The panel container isn't in front | Select `conScopeN` (or `conScopeD`) and **⋯ › Reorder › Bring to front**. It must be at the top of the screen's list in the Tree view |
| The panel's controls landed outside the white box | They were inserted with the screen or the outer container selected | Cut them (**Ctrl+X**), select `conScopeBoxN`, and paste (**Ctrl+V**) |
| Emails or the archive show no rows | The flow's **From** doesn't read ScopeItems | Open **Get item** (or the trigger) › **Show raw outputs**, check `ScopeItems` is there, and compare with the From expression |
| *The template language function 'json' expects…* in a flow | ScopeItems has something that isn't valid JSON | Check the value in SharePoint; it should start with `[` |
| The CM-3 form still shows `{{CI1Name}}` | The old template is still in **Change Templates** | Upload the new **CR-Template.docx** with **Replace** (8a) |
| The CM-3 form shows `{{Scope.Item}}` | The old script is still saved | Paste the new **Fill-CR-Template.ts** into **Fill CR template** and save (8a) |
| Section 4 has one blank row | **Values** has no `"Scope"` line, or **Scope list** is missing | Check 8b and 8c. In the run, **Values** should show `"Scope": "[{…}]"` |
| *(Option A)* Section 4 is empty, or shows `body('Scope_rows')` | **Scope rows** is missing or named differently, or the old Report HTML is still pasted | Check the Select is named exactly `Scope rows`, and paste the new CR-Form-Report.html again (8d) |
