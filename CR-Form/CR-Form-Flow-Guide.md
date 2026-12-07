# CM-3 Change Request form: filled in automatically after CAB approval

When the CAB (or, for an Emergency change, the ECAB) approves a change and it moves on, a flow fills in the official **CM-3 Change Request** Word form from the request and attaches it to the request as a .docx.

- **Who sees it:** anyone who opens the request. It's in **Attachments**, named e.g. *CR-2026-005 - CM-3 Change Request 2026-12-04 1432.docx*.
- **When:** each time a request moves out of the CAB or ECAB to its next stage. If a change is sent back and approved again, a new form is attached next to the old one, with its own date and time.
- **Rejected changes** don't get one.
- **Archive:** the form is an attachment, so the archive flow files it with the others when the change closes.

**No Premium needed.** Power Automate's own *Populate a Microsoft Word template* is Premium, so this uses two standard pieces instead:
1. **The template** has `{{placeholders}}` where the values go.
2. **An Office Script**, run by Excel Online's **Run script** (standard), fills the placeholders and builds the finished .docx.

**Before you start:**
- **The portal changes** in [Portal-Changes.md](Portal-Changes.md): the extra fields and assignees before the CAB. The **A6 Systems** list is on hold; see *Adding A6 Systems later*.
- **Office Scripts** turned on. You've checked this already: Excel for the web shows **Automate › New Script**.

**Time:** about 2 hours.

---

## Step 1 — The template

### 1a. The placeholder version
[CR-Template.docx](CR-Template.docx) is the CM-3 template with every hint replaced by a placeholder. For example, `[CR-YYYY-NNN]` became `{{CRNumber}}`, and the box in front of *Hardware* became `{{chkHardware}}`. Everything else is unchanged: layout, header, footer and sensitivity label.

If the official template changes, rebuild it from the new version:
```powershell
./Build-CRTemplatePlaceholders.ps1 -Template "$HOME\Downloads\CR_Change_Request_Template.docx" -OutFile ".\CR-Template.docx"
```
The script warns about any hint it can't find, for example if the wording changed.

You can also edit the template in Word yourself: move text, restyle, or type a placeholder such as `{{eMASS}}` anywhere. Keep the names exactly as in the table in 1c.

### 1b. Upload it
1. On the SharePoint site, open **Documents › Change Templates**, the folder that holds the Rollback Plan template.
2. Upload **CR-Template.docx**.
3. In the same folder, create a blank Excel workbook: **+ New › Excel workbook**, named `CR Form Generator.xlsx`. **Run script** has to run "in" a workbook. It doesn't change anything in it.

> **Sensitivity label:** if the template's label **encrypts** the file, the flow can't read it, and the script stops with *"The template is not a .docx (zip) file."* A label that only marks the document is fine.

### 1c. The placeholders

| Section | Placeholder | Filled with |
|---|---|---|
| 1 | `{{CRNumber}}` · `{{DateOpened}}` · `{{Title}}` | CR number, date submitted, title |
| 1 | `{{SystemName}}` | A6 program |
| 1 | `{{eMASS}}` · `{{SystemAcronym}}` · `{{AuthStatus}}` · `{{ISSM}}` · `{{ProgramManager}}` | From the program's row in **A6 Systems**. *On hold: blank for now* |
| 1 | `{{Originator}}` · `{{OriginatorContact}}` | Requested by, with office and job title from their profile · DSN and email |
| 2 | `{{chkHardware}}` `{{chkSoftware}}` `{{chkFirmware}}` `{{chkNetwork}}` `{{chkArchitecture}}` `{{chkDocumentation}}` `{{chkPersonnel}}` `{{chkOther}}` · `{{OtherType}}` | The Category and the ticked *Also affects* boxes |
| 2 | `{{chkRoutine}}` `{{chkUrgent}}` `{{chkEmergency}}` | Emergency change type → Emergency; Priority 1 or 2 → Urgent; otherwise Routine |
| 2 | `{{chkTempYes}}` `{{chkTempNo}}` · `{{TempWindow}}` | Temporary / test / demo, and its dates |
| 2 | `{{chkPathTBC}}` `{{chkPathNSI}}` `{{chkPathSIA}}` `{{chkPathEmergency}}` | Requested path |
| 3 | `{{From}}` · `{{To}}` · `{{Why}}` | Baseline · Description · Justification |
| 4 | `{{CI1Name}}` `{{CI1Baseline}}` `{{CI1Change}}` | Software: name, current version, new version. Hardware: make and model, serials, replacement serials |
| 4 | `{{CI2Name}}` `{{CI2Baseline}}` `{{CI2Change}}` · `{{OtherScope}}` | *N/A* · Affected systems |
| 5 | `{{Implementer}}` · `{{ImplementerOrg}}` | Assignees · first assignee's office and job title |
| 5 | `{{WindowBegin}}` · `{{WindowEnd}}` · `{{Rollback}}` | Planned start and end · *See the attached Rollback Plan:* and the name of the attachment with "rollback" in its name |
| 6 | `{{OriginatorName}}` · `{{SubmittedDate}}` | Requested by · date submitted |
| 6 | `{{chkApproverISSM}}` `{{chkApproverPM}}` · `{{ApproverName}}` · `{{ApprovedDate}}` | Ticked when the CAB approver is that system's ISSM or PM · CAB approver · date it left the CAB |
| 6 | `{{chkApproved}}` `{{chkApprovedConditions}}` `{{chkDisapproved}}` `{{chkHold}}` · `{{Conditions}}` | CAB (or ECAB) decision · CAB (or ECAB) notes |

**Rules:**
- A `chk` placeholder becomes **☒** when its value is true, and **☐** otherwise.
- Every other placeholder becomes its value, with line breaks kept.
- A placeholder with no value comes out blank.

---

## Step 2 — The Office Script
1. Open **CR Form Generator.xlsx** in Excel for the web.
2. **Automate › New Script**. Select everything in the code editor, delete it, and paste in the whole of [Fill-CR-Template.ts](Fill-CR-Template.ts).
3. Click the script's name at the top (*Script 1*), rename it `Fill CR template`, and click **Save script**.

The script is saved in **your** OneDrive (*Documents › Office Scripts*), and the flow runs it from there. **Build the flow with the same account**, because Run script only lists the scripts of the account its connection uses.

> **If the flow's owner might change:** in OneDrive, copy `Fill CR template.osts` from *Documents › Office Scripts* to **Change Templates** on the site. Then in Step 4 use **Run script from SharePoint library** instead of **Run script**. The settings are the same, plus the script's location.

---

## Step 3 — Test the script (5 minutes)
Check the script works in your tenant before building the real flow.

1. **+ Create › Instant cloud flow**, name it `TEST – CR form script`, pick **Manually trigger a flow**, and click **Create**.
2. **Get file content using path** (SharePoint). **Site Address:** your site. **File Path:** browse to `CR-Template.docx`. Rename it `Get template`.
3. **Run script** (Excel Online (Business)):
   - **Location:** your site. **Document Library:** Documents. **File:** `CR Form Generator.xlsx`. **Script:** `Fill CR template`.
   - **templateBase64:** the expression `body('Get_template')?['$content']`
   - **valuesJson:** type this as plain text:
     ```json
     {"CRNumber": "CR-TEST-001", "Title": "Script test", "chkHardware": true, "From": "First line\nSecond line"}
     ```
4. **Create file** (SharePoint). **Folder Path:** `/Shared Documents/Change Templates`. **File Name:** `CR-TEST-001.docx`. **File Content:** the expression `base64ToBinary(body('Run_script')?['result'])`.
5. **Save**, then **Test › Manually › Run flow**.
6. Open **CR-TEST-001.docx**. It should show *CR-TEST-001*, *Script test*, **☒ Hardware**, *First line* and *Second line* on two lines in **From**, and every other placeholder blank.

If it opens, delete the test file and the test flow. If not, see **Troubleshooting**.

---

## Step 4 — The flow

### 4a. Trigger
1. **+ Create › Automated cloud flow**, name it `Change Request – CR form`, pick **When an item is created** (SharePoint), and click **Create**.
2. **Site Address:** your site. **List Name:** **Change Request History**.
3. **Run only when a request leaves the CAB or ECAB for its next stage.** Open **⋯ › Settings**, under **Trigger conditions** click **+ Add**, paste this, and click **Done**:
   ```
   @and(contains(createArray('Change Advisory Board', 'Emergency CAB'), coalesce(triggerBody()?['FromStage'], '')), contains(createArray('Change Authority', 'Implementation'), coalesce(triggerBody()?['ToStage'], '')))
   ```
   A rejection goes to *Close* and Send back goes to an earlier stage, so neither one runs the flow.

### 4b. Gather the data
Add these actions in order. **Rename each one exactly as shown** (**⋯ › Rename**, then press **Enter** or click away so the new name sticks). Enter every value marked *(expression)* with **fx / Expression**.

| # | Action | Rename to | Settings |
|---|---|---|---|
| 1 | **Compose** | `RequestID` | Inputs: `triggerBody()?['RequestID']` *(expression)* |
| 2 | **Get item** (SharePoint) | `Get item` | Your site · **Change Requests** · Id: `outputs('RequestID')` *(expression)* |
| 3 | **Compose** | `CRNumber` | `coalesce(body('Get_item')?['CRNumber'], concat('CR-', formatNumber(int(outputs('RequestID')), '00000')))` *(expression)* |
| 4 | **Compose** | `Program` | `coalesce(body('Get_item')?['A6Program_x002c__x0020_DSN_x002c'], '')` *(expression)* |
| 5 | *(on hold: skip)* | | Leave out **Get system** until the A6 Systems list exists |
| 6 | **Compose** | `System` | `json('{}')` *(expression)*. An empty record: the system fields come out blank |
| 7 | **Compose** | `Assignee list` | see below |
| 8 | **Select** | `Implementer names` | **From:** `outputs('Assignee_list')` *(expression)* · click the **Map** switch to text mode · **Map:** `item()?['DisplayName']` *(expression)* |
| 9 | **Get user profile (V2)** (Office 365 Users) | `Get requester` | **User (UPN):** `coalesce(body('Get_item')?['RequesterEmail'], '')` *(expression)* |
| 10 | **Get user profile (V2)** (Office 365 Users) | `Get implementer` | **User (UPN):** `coalesce(first(outputs('Assignee_list'))?['Email'], '')` *(expression)* |
| 11 | **Compose** | `Decision` | `if(equals(triggerBody()?['FromStage'], 'Emergency CAB'), coalesce(body('Get_item')?['ECABDecision']?['Value'], ''), coalesce(body('Get_item')?['CABDecision']?['Value'], ''))` *(expression)* |
| 12 | **Compose** | `Board notes` | `if(equals(triggerBody()?['FromStage'], 'Emergency CAB'), coalesce(body('Get_item')?['ECABNotes'], ''), coalesce(body('Get_item')?['CABNotes'], ''))` *(expression)* |
| 13 | **Get attachments** (SharePoint) | `Get attachments` | Your site · **Change Requests** · **Id:** `outputs('RequestID')` *(expression)* |
| 14 | **Filter array** | `Rollback files` | **From:** `body('Get_attachments')` *(expression)* · click **Edit in advanced mode** and paste `@contains(toLower(item()?['DisplayName']), 'rollback')` |

**`Assignee list` › Inputs** *(expression)*. This works whether **Assignee** holds one person or several:
```
if(empty(body('Get_item')?['Assignee']), json('[]'), if(startsWith(string(body('Get_item')?['Assignee']), '['), body('Get_item')?['Assignee'], createArray(body('Get_item')?['Assignee'])))
```

**Keep going if a profile isn't found.** A requester or assignee who isn't in the directory makes **Get requester** or **Get implementer** fail. That should only leave their office blank on the form, not stop the flow:
1. On **Get implementer**, open **⋯ › Settings › Run after**, select **Get requester**, and tick **is successful**, **has failed** and **is skipped**.
2. On **Decision**, do the same for **Get implementer**.

### 4c. The values for the form
Add a **Compose**, rename it `Values`, and paste this into **Inputs** as it is, not as an expression. Each `@{…}` becomes the request's value when the flow runs.

```json
{
  "CRNumber": "@{outputs('CRNumber')}",
  "DateOpened": "@{convertFromUtc(body('Get_item')?['Created'], 'W. Europe Standard Time', 'dd MMM yyyy')}",
  "SystemName": "@{outputs('Program')}",
  "eMASS": "@{coalesce(outputs('System')?['eMASSID'], '')}",
  "SystemAcronym": "@{coalesce(outputs('System')?['Acronym'], '')}",
  "AuthStatus": "@{coalesce(outputs('System')?['AuthorizationStatus'], '')}",
  "Originator": "@{body('Get_item')?['RequestedBy']}@{if(empty(body('Get_requester')?['department']), '', concat(', ', body('Get_requester')?['department']))}@{if(empty(body('Get_requester')?['jobTitle']), '', concat(', ', body('Get_requester')?['jobTitle']))}",
  "OriginatorContact": "DSN @{coalesce(body('Get_item')?['DSN'], '—')} / @{coalesce(body('Get_item')?['RequesterEmail'], '')}",
  "ISSM": "@{coalesce(outputs('System')?['ISSM']?['DisplayName'], '')}",
  "ProgramManager": "@{coalesce(outputs('System')?['ProgramManager']?['DisplayName'], '')}",
  "Title": "@{body('Get_item')?['Title']}",

  "chkHardware": "@{or(contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Hardware'), equals(body('Get_item')?['Category']?['Value'], 'Hardware'))}",
  "chkSoftware": "@{or(contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Software'), equals(body('Get_item')?['Category']?['Value'], 'Software'))}",
  "chkFirmware": "@{contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Firmware')}",
  "chkNetwork": "@{or(contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Network'), equals(body('Get_item')?['Category']?['Value'], 'Network'))}",
  "chkArchitecture": "@{contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Architecture')}",
  "chkDocumentation": "@{contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Documentation')}",
  "chkPersonnel": "@{contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Personnel')}",
  "chkOther": "@{contains(coalesce(body('Get_item')?['CRChangeTypes'], ''), 'Other')}",
  "OtherType": "@{coalesce(body('Get_item')?['CRChangeTypeOther'], '')}",

  "chkEmergency": "@{equals(body('Get_item')?['ChangeType']?['Value'], 'Emergency')}",
  "chkUrgent": "@{and(not(equals(body('Get_item')?['ChangeType']?['Value'], 'Emergency')), or(startsWith(coalesce(body('Get_item')?['Priority']?['Value'], ''), '1'), startsWith(coalesce(body('Get_item')?['Priority']?['Value'], ''), '2')))}",
  "chkRoutine": "@{and(not(equals(body('Get_item')?['ChangeType']?['Value'], 'Emergency')), not(startsWith(coalesce(body('Get_item')?['Priority']?['Value'], ''), '1')), not(startsWith(coalesce(body('Get_item')?['Priority']?['Value'], ''), '2')))}",

  "chkTempYes": "@{equals(body('Get_item')?['TemporaryChange'], true)}",
  "chkTempNo": "@{not(equals(body('Get_item')?['TemporaryChange'], true))}",
  "TempWindow": "@{if(equals(body('Get_item')?['TemporaryChange'], true), concat(if(empty(body('Get_item')?['TemporaryStart']), '', formatDateTime(body('Get_item')?['TemporaryStart'], 'dd MMM yyyy')), ' – ', if(empty(body('Get_item')?['TemporaryEnd']), '', formatDateTime(body('Get_item')?['TemporaryEnd'], 'dd MMM yyyy'))), '')}",

  "chkPathTBC": "@{or(empty(body('Get_item')?['RequestedPath']?['Value']), startsWith(coalesce(body('Get_item')?['RequestedPath']?['Value'], ''), 'To be'))}",
  "chkPathNSI": "@{startsWith(coalesce(body('Get_item')?['RequestedPath']?['Value'], ''), 'NSI')}",
  "chkPathSIA": "@{equals(body('Get_item')?['RequestedPath']?['Value'], 'SIA Required')}",
  "chkPathEmergency": "@{startsWith(coalesce(body('Get_item')?['RequestedPath']?['Value'], ''), 'Emergency')}",

  "From": "@{coalesce(body('Get_item')?['Baseline'], '')}",
  "To": "@{coalesce(body('Get_item')?['Description'], '')}",
  "Why": "@{coalesce(body('Get_item')?['Justification'], '')}",

  "CI1Name": "@{if(equals(body('Get_item')?['Category']?['Value'], 'Software'), coalesce(body('Get_item')?['SoftwareName'], ''), if(equals(body('Get_item')?['Category']?['Value'], 'Hardware'), trim(concat(coalesce(body('Get_item')?['HardwareMake'], ''), ' ', coalesce(body('Get_item')?['HardwareModel'], ''))), ''))}",
  "CI1Baseline": "@{if(equals(body('Get_item')?['Category']?['Value'], 'Software'), trim(concat(coalesce(body('Get_item')?['SoftwareName'], ''), ' ', coalesce(body('Get_item')?['CurrentVersion'], ''))), if(equals(body('Get_item')?['Category']?['Value'], 'Hardware'), concat(trim(concat(coalesce(body('Get_item')?['HardwareMake'], ''), ' ', coalesce(body('Get_item')?['HardwareModel'], ''))), if(empty(body('Get_item')?['SerialNumbers']), '', concat(' — S/N ', replace(body('Get_item')?['SerialNumbers'], decodeUriComponent('%0A'), ', ')))), ''))}",
  "CI1Change": "@{if(and(equals(body('Get_item')?['Category']?['Value'], 'Software'), not(empty(body('Get_item')?['NewVersion']))), concat('Version ', body('Get_item')?['NewVersion']), if(and(equals(body('Get_item')?['Category']?['Value'], 'Hardware'), not(empty(body('Get_item')?['NewSerialNumbers']))), concat('Replacement S/N ', replace(body('Get_item')?['NewSerialNumbers'], decodeUriComponent('%0A'), ', ')), 'See section 3 (To)'))}",
  "CI2Name": "N/A",
  "CI2Baseline": "",
  "CI2Change": "",
  "OtherScope": "@{coalesce(body('Get_item')?['AffectedSystems'], 'None')}",

  "Implementer": "@{if(empty(body('Implementer_names')), 'TBD', join(body('Implementer_names'), ', '))}",
  "ImplementerOrg": "@{coalesce(body('Get_implementer')?['department'], '')}@{if(empty(body('Get_implementer')?['jobTitle']), '', concat(' / ', body('Get_implementer')?['jobTitle']))}",
  "WindowBegin": "@{if(empty(body('Get_item')?['PlannedStart']), '', convertFromUtc(body('Get_item')?['PlannedStart'], 'W. Europe Standard Time', 'dd MMM yyyy'))}",
  "WindowEnd": "@{if(empty(body('Get_item')?['PlannedEnd']), '', convertFromUtc(body('Get_item')?['PlannedEnd'], 'W. Europe Standard Time', 'dd MMM yyyy'))}",
  "Rollback": "@{if(empty(body('Rollback_files')), 'See the Rollback Plan attached to the request.', concat('See the attached Rollback Plan: ', first(body('Rollback_files'))?['DisplayName']))}",

  "OriginatorName": "@{body('Get_item')?['RequestedBy']}",
  "SubmittedDate": "@{convertFromUtc(body('Get_item')?['Created'], 'W. Europe Standard Time', 'dd MMM yyyy')}",
  "ApproverName": "@{coalesce(body('Get_item')?['CABApprover']?['DisplayName'], '')}",
  "chkApproverISSM": "@{and(not(empty(body('Get_item')?['CABApprover']?['Email'])), equals(toLower(coalesce(body('Get_item')?['CABApprover']?['Email'], '')), toLower(coalesce(outputs('System')?['ISSM']?['Email'], ''))))}",
  "chkApproverPM": "@{and(not(empty(body('Get_item')?['CABApprover']?['Email'])), equals(toLower(coalesce(body('Get_item')?['CABApprover']?['Email'], '')), toLower(coalesce(outputs('System')?['ProgramManager']?['Email'], ''))))}",
  "ApprovedDate": "@{convertFromUtc(triggerBody()?['Created'], 'W. Europe Standard Time', 'dd MMM yyyy')}",
  "chkApproved": "@{equals(outputs('Decision'), 'Approved')}",
  "chkApprovedConditions": "@{equals(outputs('Decision'), 'Approved with conditions')}",
  "chkDisapproved": "@{equals(outputs('Decision'), 'Rejected')}",
  "chkHold": "@{equals(outputs('Decision'), 'Hold')}",
  "Conditions": "@{outputs('Board_notes')}"
}
```

**Notes:**
- **Dates** use `W. Europe Standard Time`, the same as the other flows. Change it in every line if you use another time zone.
- **Names** are the full directory names, e.g. *BOWMAN, KEEGAN L CTR USAF USAFE A6/A654*.
- **Rollback / back-out** names the first attachment with *rollback* in its file name, e.g. *See the attached Rollback Plan: Rollback-Plan-CR-2026-005.pdf*. If no attachment name has *rollback* in it, the form says *See the Rollback Plan attached to the request.*
- **Signatures** aren't filled in. The form gets the names and dates, and is signed afterwards where your process needs it.
- **If a value is wrong or blank,** open **Get item › Show raw outputs** and check the column's internal name, as for A6 program.

### 4d. Build the form and attach it

| # | Action | Rename to | Settings |
|---|---|---|---|
| 1 | **Get file content using path** (SharePoint) | `Get template` | Your site · **File Path:** browse to `Change Templates/CR-Template.docx` |
| 2 | **Run script** (Excel Online (Business)) | `Run script` | **Location:** your site · **Document Library:** Documents · **File:** `Change Templates/CR Form Generator.xlsx` · **Script:** `Fill CR template` · **templateBase64:** `body('Get_template')?['$content']` *(expression)* · **valuesJson:** `string(outputs('Values'))` *(expression)* |
| 3 | **Add attachment** (SharePoint) | `Attach form` | Your site · **Change Requests** · **Id:** `outputs('RequestID')` *(expression)* · **File Name:** type `@{outputs('CRNumber')} - CM-3 Change Request @{convertFromUtc(utcNow(), 'W. Europe Standard Time', 'yyyy-MM-dd HHmm')}.docx`, entering the two `@{…}` parts as expressions · **File Content:** `base64ToBinary(body('Run_script')?['result'])` *(expression)* |

**Save.** The whole flow:
> Trigger (History: CAB/ECAB → next stage) → RequestID → Get item → CRNumber → Program → Get system → System → Assignee list → Implementer names → Get requester → Get implementer → Decision → Board notes → Get attachments → Rollback files → Values → Get template → Run script → Attach form

---

## Step 5 — Tests

| # | Do this | Expect |
|---|---|---|
| 1 | Take a **Normal Hardware** request with a CAB approver and assignees through the CAB: decision **Approved**, then **Move** | The flow runs once. The request gets *CR-… - CM-3 Change Request ….docx* under Attachments |
| 2 | Open the form | Section 1 has the CR number, dates, program, requester and title (eMASS, acronym, status, ISSM and PM blank while A6 Systems is on hold); ☒ for the ticked change types; ☒ Routine/Urgent/Emergency to match; From/To/Why filled; the hardware row in Scope; the implementer and window; ☒ Approved as requested; the CAB approver and today's date |
| 3 | *(after A6 Systems is added)* Make the CAB approver the program's **ISSM** in A6 Systems, then repeat 1 on another request | ☒ ISSM in section 6 |
| 4 | At CAB choose **Approved with conditions**, write the conditions in CAB notes, and Move | ☒ Approved with conditions; the conditions are printed |
| 5 | Take an **Emergency** request through the ECAB | The form is attached when it moves to Implementation, with the ECAB decision and notes |
| 6 | **Reject** a request at CAB | No form (the flow doesn't run) |
| 7 | **Send back** from CAB | No form |
| 8 | A request with program **Other** | The form is attached; eMASS, acronym, status, ISSM and PM are blank |
| 9 | A requester who isn't in the directory | **Get requester** shows as failed, but the run succeeds and the form is attached without their office |
| 10 | Close the request | The archive folder contains the form with the other attachments |

---

## Adding A6 Systems later
When the program details are known:
1. Create the **A6 Systems** list and fill in one row per program (Portal-Changes.md, Step 1).
2. In the flow, **between Program and System**, add **Get items** (SharePoint), renamed `Get system`:
   - **Site Address:** your site
   - **List Name:** **A6 Systems**
   - **Filter Query:** type `Title eq '`, insert the expression `replace(outputs('Program'), '''', '''''')`, then type `'`
   - **Top Count:** `1`
3. Change **System › Inputs** to the expression `first(body('Get_system')?['value'])`.
4. **Save**, then run tests 2 and 3 again.

Nothing else changes. **Values** already reads eMASS, acronym, status, ISSM and PM from **System**.

---

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| The flow never runs | The trigger condition isn't saved, or the trigger watches the wrong list | Check the trigger is on **Change Request History** and the condition from 4a is under **⋯ › Settings** |
| **Run script** doesn't list *Fill CR template* | The script was saved under another account, or not saved | Open the workbook with the account the flow's Excel connection uses, and save the script again (Step 2) |
| *The template is not a .docx (zip) file* | **templateBase64** isn't the file content, or the template is encrypted by its label | Use exactly `body('Get_template')?['$content']`, and check the template's label doesn't encrypt it |
| *Unexpected token… in JSON* | **valuesJson** isn't valid JSON | Use `string(outputs('Values'))`. If you changed **Values**, check every line ends in a comma except the last |
| Word says the file has *unreadable content* | The template was edited and a placeholder landed somewhere Word doesn't allow text | Undo the last edit to CR-Template.docx, or rebuild it with `Build-CRTemplatePlaceholders.ps1` |
| A `{{Name}}` shows in the form | The name in the template doesn't match a key in **Values**, e.g. a typo | Fix the spelling in the template or in Values. Names are case-sensitive |
| Every box shows ☐ | The `chk…` values are blank | Check the expressions in **Values** (Show raw outputs on Values) |
| Section 1 system details are blank | No **A6 Systems** row whose System name matches the program exactly | Add the row or fix its spelling. Compare with **Program** in the run |
| **Attach form** fails: *already exists* | Two runs in the same minute | Run it again. The time in the name makes it unique |
| The app says the item was *changed by another user* right after a move | The flow attached the form while the request was open | Go back to the board and open the request again |
