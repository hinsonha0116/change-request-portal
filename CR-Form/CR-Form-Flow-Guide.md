# CM-3 Change Request form: filled in automatically after Change Authority approval

When the Change Authority (or, for an Emergency change, the ECAB) approves a change and it moves to Implementation, a flow fills in the official **CM-3 Change Request** form from the request and attaches it to the request, as a Word file or as a PDF (Option A).

- **Who sees it:** anyone who opens the request. It's in **Attachments**, named e.g. *CR-2026-005 - CM-3 - Replace core switch firmware.docx* (or *.pdf*).
- **When:** each time a request moves from Change Authority (Normal changes) or the ECAB (Emergency changes) to Implementation. By then the CAB and the Change Authority have both decided, so the form has the CAB decision and notes and the Change Authority's conditions. If a change is sent back and approved again, the new form replaces the old one.
- **Rejected changes** don't get one, and neither do Standard changes, which skip the boards.
- **Archive:** the form is an attachment, so the archive flow files it with the others when the change closes.

**No Premium needed.** Power Automate's own *Populate a Microsoft Word template* is Premium, so there are two ways to build the file, and the flow is the same up to the last few actions:

| | **Word form (.docx)**, Steps 1–3 and 4d | **Option A: PDF copy**, 4e |
|---|---|---|
| What's attached | The real CM-3 Word template, filled in | A PDF laid out like the template, with the same sections, colours and wording |
| How | The template has `{{placeholders}}`. An **Office Script**, run by Excel Online's **Run script**, fills them in and builds the .docx | The flow builds the form as a web page ([CR-Form-Report.html](CR-Form-Report.html)), and OneDrive's **Convert file** turns it into a PDF, the same way as the archive PDF |
| Needs | **Office Scripts** turned on (Excel for the web shows **Automate**) | Nothing extra |
| Differences | None, it's the template | The page header and footer print once rather than on every page, there are no page numbers, and spacing may differ slightly. See [CR-Form-Preview.html](CR-Form-Preview.html) for a sample |

**If Excel for the web doesn't show Automate,** use Option A: skip Steps 1–3, build 4a–4c, then 4e instead of 4d.

**Before you start:** the portal changes in [Portal-Changes.md](Portal-Changes.md). The extra fields, the A6 Systems list and assignees before the CAB are built; the Change Authority conditions box (Step 1 there) is new.

> **Scope table:** the template, script and Option A page in this folder now repeat section 4's row once per item from the request's **Scope** table. Build the flow as below, with the changes in Step 8 of [Scope-Table-Updates.md](../Scope-Table-Updates.md): a `Scope list` step, a `"Scope"` value in place of the six `CI…` values (and in 1c, `{{Scope.No}}`, `{{Scope.Item}}`, `{{Scope.Baseline}}`, `{{Scope.Change}}` in place of `{{CI1…}}`/`{{CI2…}}`), and for Option A a `Scope rows` step.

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
| 1 | `{{eMASS}}` · `{{SystemAcronym}}` · `{{AuthStatus}}` · `{{ISSM}}` · `{{ProgramManager}}` | From the program's row in **A6 Systems** |
| 1 | `{{Originator}}` · `{{OriginatorContact}}` | Requested by, with office and job title from their profile · DSN and email |
| 2 | `{{chkHardware}}` `{{chkSoftware}}` `{{chkFirmware}}` `{{chkNetwork}}` `{{chkArchitecture}}` `{{chkDocumentation}}` `{{chkPersonnel}}` `{{chkOther}}` · `{{OtherType}}` | The Category and the ticked *Also affects* boxes |
| 2 | `{{chkRoutine}}` `{{chkUrgent}}` `{{chkEmergency}}` | Emergency change type → Emergency; Priority 1 or 2 → Urgent; otherwise Routine |
| 2 | `{{chkTempYes}}` `{{chkTempNo}}` · `{{TempWindow}}` | Not used: left blank to fill in by hand |
| 2 | `{{chkPathTBC}}` `{{chkPathNSI}}` `{{chkPathSIA}}` `{{chkPathEmergency}}` | Not used: left blank to fill in by hand |
| 3 | `{{From}}` · `{{To}}` · `{{Why}}` | Baseline · Description · Justification |
| 4 | `{{CI1Name}}` `{{CI1Baseline}}` `{{CI1Change}}` | Software: name, current version, new version. Hardware: make and model, serials, replacement serials |
| 4 | `{{CI2Name}}` `{{CI2Baseline}}` `{{CI2Change}}` · `{{OtherScope}}` | *N/A* · Affected systems |
| 5 | `{{Implementer}}` · `{{ImplementerOrg}}` | Assignees · first assignee's office and job title |
| 5 | `{{WindowBegin}}` · `{{WindowEnd}}` · `{{Rollback}}` | Planned start and end · *See the attached Rollback Plan:* and the name of the attachment with "rollback" in its name |
| 6 | `{{OriginatorName}}` · `{{SubmittedDate}}` | Requested by · date submitted |
| 6 | `{{chkApproverISSM}}` `{{chkApproverPM}}` · `{{ApproverName}}` · `{{ApprovedDate}}` | Ticked when the CAB approver is that system's ISSM or PM · CAB approver · date it left the CAB |
| 6 | `{{chkApproved}}` `{{chkApprovedConditions}}` `{{chkDisapproved}}` `{{chkHold}}` · `{{Conditions}}` | CAB (or ECAB) decision · CAB (or ECAB) notes, then *Change Authority:* and the Change Authority conditions / justification, if any |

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
3. **Run only when a request leaves Change Authority or the ECAB for Implementation.** Open **⋯ › Settings**, under **Trigger conditions** click **+ Add**, paste this, and click **Done**:
   ```
   @and(contains(createArray('Change Authority', 'Emergency CAB'), coalesce(triggerBody()?['FromStage'], '')), equals(coalesce(triggerBody()?['ToStage'], ''), 'Implementation'))
   ```
   - **Normal changes** go CAB → Change Authority → Implementation, so the form is made when the Change Authority approves.
   - **Emergency changes** skip Change Authority and go ECAB → Implementation, so the form is made when the ECAB approves.
   - A rejection goes to *Close* and Send back goes to an earlier stage, so neither one runs the flow.

   > **Already built with the older condition** (CAB or ECAB → next stage)? In **⋯ › Settings**, delete the old condition (the bin icon next to it), add this one, and click **Done**.

### 4b. Gather the data
Add these actions in order. **Rename each one exactly as shown** (**⋯ › Rename**, then press **Enter** or click away so the new name sticks). Enter every value marked *(expression)* with **fx / Expression**.

| # | Action | Rename to | Settings |
|---|---|---|---|
| 1 | **Compose** | `RequestID` | Inputs: `triggerBody()?['RequestID']` *(expression)* |
| 2 | **Get item** (SharePoint) | `Get item` | Your site · **Change Requests** · Id: `outputs('RequestID')` *(expression)* |
| 3 | **Compose** | `CRNumber` | `coalesce(body('Get_item')?['CRNumber'], concat('CR-', formatNumber(int(outputs('RequestID')), '00000')))` *(expression)* |
| 4 | **Compose** | `Program` | `coalesce(body('Get_item')?['A6Program_x002c__x0020_DSN_x002c'], '')` *(expression)* |
| 5 | **Get items** (SharePoint) | `Get system` | Your site · **A6 Systems** · **Filter Query:** `concat('Title eq ''', replace(outputs('Program'), '''', ''''''), '''')` *(expression: it must show as one token, not as text)* · **Top Count:** `1` |
| 6 | **Compose** | `System` | `first(body('Get_system')?['value'])` *(expression)* |
| 7 | **Compose** | `Assignee list` | see below |
| 8 | **Select** | `Implementer names` | **From:** `outputs('Assignee_list')` *(expression)* · click the **Map** switch to text mode · **Map:** `item()?['DisplayName']` *(expression)* |
| 9 | **Get user profile (V2)** (Office 365 Users) | `Get requester` | **User (UPN):** `coalesce(body('Get_item')?['RequesterEmail'], '')` *(expression)* |
| 10 | **Get user profile (V2)** (Office 365 Users) | `Get implementer` | **User (UPN):** `coalesce(first(outputs('Assignee_list'))?['Email'], '')` *(expression)* |
| 11 | **Compose** | `Decision` | `if(equals(triggerBody()?['FromStage'], 'Emergency CAB'), coalesce(body('Get_item')?['ECABDecision']?['Value'], ''), coalesce(body('Get_item')?['CABDecision']?['Value'], ''))` *(expression)* |
| 12 | **Compose** | `Board notes` | `if(equals(triggerBody()?['FromStage'], 'Emergency CAB'), coalesce(body('Get_item')?['ECABNotes'], ''), coalesce(body('Get_item')?['CABNotes'], ''))` *(expression)* |
| 13 | **Get attachments** (SharePoint) | `Get attachments` | Your site · **Change Requests** · **Id:** `outputs('RequestID')` *(expression)* |
| 14 | **Filter array** | `Rollback files` | **From:** `body('Get_attachments')` *(expression)* · click **Edit in advanced mode** and paste `@contains(toLower(item()?['DisplayName']), 'rollback')` |
| 15 | **Compose** | `Form name` | see below |
| 16 | **Filter array** | `Old forms` | **From:** `body('Get_attachments')` *(expression)* · click **Edit in advanced mode** and paste `@and(startsWith(toLower(item()?['DisplayName']), toLower(concat(outputs('CRNumber'), ' - CM-3'))), or(endsWith(toLower(item()?['DisplayName']), '.pdf'), endsWith(toLower(item()?['DisplayName']), '.docx')))` |

**`Form name` › Inputs** *(expression)*:
```
concat(outputs('CRNumber'), ' - CM-3 - ', trim(take(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(coalesce(body('Get_item')?['Title'], 'Untitled'), '\', '-'), '/', '-'), ':', '-'), '*', ''), '?', ''), '"', ''), '<', ''), '>', ''), '|', '-'), '#', ''), '%', ''), 100)))
```
This is the attachment's name without its extension: *CR-2026-012 - CM-3 - Replace core switch firmware*. Characters SharePoint doesn't allow in file names are changed or removed (`\ / : |` become `-`; `* ? " < > # %` are dropped), and the title is cut to 100 characters.

**`Old forms`** finds any form already attached to this request, for example from an earlier pass through Change Authority. It matches every attachment whose name starts with the CR number and *- CM-3* and ends in *.pdf* or *.docx*, so it also catches a form made before the title was changed, or one with the older *CM-3 Change Request* name. The **Remove old forms** step in 4d or 4e deletes them just before the new form is attached.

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
  "Conditions": "@{if(empty(body('Get_item')?['AuthorityConditions']), outputs('Board_notes'), concat(if(empty(outputs('Board_notes')), '', concat('CAB: ', outputs('Board_notes'), decodeUriComponent('%0A%0A'))), 'Change Authority: ', body('Get_item')?['AuthorityConditions']))}"
}
```

**Notes:**
- **Dates** use `W. Europe Standard Time`, the same as the other flows. Change it in every line if you use another time zone.
- **Names** are the full directory names, e.g. *BOWMAN, KEEGAN L CTR USAF USAFE A6/A654*.
- **Rollback / back-out** names the first attachment with *rollback* in its file name, e.g. *See the attached Rollback Plan: Rollback-Plan-CR-2026-005.pdf*. If no attachment name has *rollback* in it, the form says *See the Rollback Plan attached to the request.*
- **Conditions / justification** is the CAB (or ECAB) notes. When the Change Authority box ([Portal-Changes.md](Portal-Changes.md), Step 1) has text, it's added underneath, and the two parts are labelled *CAB:* and *Change Authority:*. Emergency changes have no Change Authority, so they show the ECAB notes alone.
- **Approval date** (`ApprovedDate`) is the day the request left Change Authority (or the ECAB), the day the form was made. The approver's name and the disposition are still the CAB's (or ECAB's).
- **Signatures** aren't filled in. The form gets the names and dates, and is signed afterwards where your process needs it.
- **If a value is wrong or blank,** open **Get item › Show raw outputs** and check the column's internal name, as for A6 program.

### 4d. Build the Word form and attach it
*Skip this if you use Option A (4e).*

| # | Action | Rename to | Settings |
|---|---|---|---|
| 1 | **Get file content using path** (SharePoint) | `Get template` | Your site · **File Path:** browse to `Change Templates/CR-Template.docx` |
| 2 | **Run script** (Excel Online (Business)) | `Run script` | **Location:** your site · **Document Library:** Documents · **File:** `Change Templates/CR Form Generator.xlsx` · **Script:** `Fill CR template` · **templateBase64:** `body('Get_template')?['$content']` *(expression)* · **valuesJson:** `string(outputs('Values'))` *(expression)* |
| 3 | **Apply to each** (Control) | `Remove old forms` | **Select an output from previous steps:** `body('Old_forms')` *(expression)* · inside it, add **Delete attachment** (SharePoint), rename it `Delete old form`: your site · **Change Requests** · **Id:** `outputs('RequestID')` *(expression)* · **File Identifier:** `item()?['Id']` *(expression)* |
| 4 | **Add attachment** (SharePoint) | `Attach form` | Add it **below** the loop, not inside it · your site · **Change Requests** · **Id:** `outputs('RequestID')` *(expression)* · **File Name:** `concat(outputs('Form_name'), '.docx')` *(expression)* · **File Content:** `base64ToBinary(body('Run_script')?['result'])` *(expression)* |

**Save.** The whole flow:
> Trigger (History: Change Authority or ECAB → Implementation) → RequestID → Get item → CRNumber → Program → Get system → System → Assignee list → Implementer names → Get requester → Get implementer → Decision → Board notes → Get attachments → Rollback files → Form name → Old forms → Values → Get template → Run script → Remove old forms (Delete old form) → Attach form

### 4e. Option A: build a PDF copy and attach it
*Use this instead of 4d when Office Scripts isn't available. Steps 1–3 aren't needed.*

**Check first:** OneDrive's **Convert file** must be available in your cloud. It's the same action the archive flow uses, so if the archive PDF works, this will too.

1. **The form as a web page.** Add a **Compose** after **Values**, rename it `Report HTML`, and paste in the whole of [CR-Form-Report.html](CR-Form-Report.html) as **Inputs**, as it is, not as an expression.
   - It's the layout of [CR-Form-Preview.html](CR-Form-Preview.html), with each sample value replaced by an `@{…}` that reads from **Values**.
   - Text values have `&`, `<` and `>` made safe for HTML, and line breaks kept.
   - Each box becomes ☒ when its value is true, and ☐ otherwise.
2. **Convert it and attach it:**

   | # | Action | Rename to | Settings |
   |---|---|---|---|
   | 1 | **Create file** (OneDrive for Business) | `Save temp HTML` | **Folder Path:** `/CRFormTemp` · **File Name:** `concat(outputs('CRNumber'), '.html')` *(expression)* · **File Content:** the **Outputs** of `Report HTML` |
   | 2 | **Convert file** (OneDrive for Business) | `Convert to PDF` | **File:** `body('Save_temp_HTML')?['Id']` *(expression)* · **Target type:** **PDF** |
   | 3 | **Apply to each** (Control) | `Remove old forms` | **Select an output from previous steps:** `body('Old_forms')` *(expression)* · inside it, add **Delete attachment** (SharePoint), rename it `Delete old form`: your site · **Change Requests** · **Id:** `outputs('RequestID')` *(expression)* · **File Identifier:** `item()?['Id']` *(expression)* |
   | 4 | **Add attachment** (SharePoint) | `Attach form` | Add it **below** the loop, not inside it · your site · **Change Requests** · **Id:** `outputs('RequestID')` *(expression)* · **File Name:** `concat(outputs('Form_name'), '.pdf')` *(expression)* · **File Content:** **File content** from `Convert to PDF` |
   | 5 | **Delete file** (OneDrive for Business) | `Delete temp HTML` | **File:** `body('Save_temp_HTML')?['Id']` *(expression)* |

   The `/CRFormTemp` folder in your OneDrive is created on the first run. Only the temporary web page goes there, and it's deleted straight away.

**Save.** The whole flow with Option A:
> Trigger (History: Change Authority or ECAB → Implementation) → RequestID → Get item → CRNumber → Program → Get system → System → Assignee list → Implementer names → Get requester → Get implementer → Decision → Board notes → Get attachments → Rollback files → Form name → Old forms → Values → Report HTML → Save temp HTML → Convert to PDF → Remove old forms (Delete old form) → Attach form → Delete temp HTML

> **Why the old form is deleted just before the new one is attached:** SharePoint won't attach a file whose name is already taken, so the old form has to go first. Doing it last means a failure earlier in the run (in Convert to PDF, say) leaves the old form in place.

> **If Convert file isn't available** either, skip actions 1, 2 and 5. In **Old forms**, add `.html` as a third ending. In **Attach form**, end the file name in `.html` instead of `.pdf`, and use the **Outputs** of `Report HTML` as the File Content. The form is then a web page attached to the request. It opens in any browser, and can be printed to PDF from there.

**If the template changes,** update **Report HTML** to match, for example new wording or a new row. Check how it looks first by making the same change in CR-Form-Preview.html and opening it in a browser.

---

## Step 5 — Tests

| # | Do this | Expect |
|---|---|---|
| 1 | Take a **Normal Hardware** request with a CAB approver and assignees through the CAB: decision **Approved**, then **Move** | It moves to Change Authority. The flow doesn't run, and no form is attached yet |
| 1a | At Change Authority, set the decision to **Approved** and **Move** to Implementation | The flow runs once. The request gets *CR-… - CM-3 - ….docx* (or *.pdf* with Option A) under Attachments |
| 2 | Open the form | Section 1 has the A6 Systems details; ☒ for the ticked change types; ☒ Routine/Urgent/Emergency to match; From/To/Why filled; the Scope rows; the implementer and window; ☒ Approved as requested; the CAB approver and today's date |
| 3 | Make the CAB approver the program's **ISSM** in A6 Systems, then repeat 1 on another request | ☒ ISSM in section 6 |
| 4 | At CAB choose **Approved with conditions**, write the conditions in CAB notes, and Move; then approve at Change Authority and Move | ☒ Approved with conditions; the CAB notes are printed in Conditions / justification |
| 4a | Repeat 4, and at Change Authority also fill in **Change Authority conditions / justification** | Conditions / justification shows *CAB:* with the CAB notes, a blank line, then *Change Authority:* with its text |
| 4b | Leave the CAB notes empty and fill in only the Change Authority box | Conditions / justification shows *Change Authority:* and its text |
| 5 | Take an **Emergency** request through the ECAB | The form is attached when it moves to Implementation, with the ECAB decision and notes |
| 6 | **Reject** a request at CAB, and another at Change Authority | No form (the flow doesn't run) |
| 7 | **Send back** from CAB, and from Change Authority | No form |
| 8 | A request with program **Other** | The form is attached; eMASS, acronym, status, ISSM and PM are blank |
| 9 | A requester who isn't in the directory | **Get requester** shows as failed, but the run succeeds and the form is attached without their office |
| 10 | Close the request | The archive folder contains the form with the other attachments |
| 11 | *(Option A)* Open the PDF next to CR-Form-Preview.html | Same layout and colours; your request's values in place of the samples; *&* and *<* in a description show as typed; line breaks kept |
| 12 | Take a request that already has a form back to Change Authority (send it back from Implementation), change its title, and approve it again | One form under Attachments, with the new title in its name. The old one is gone, and **Remove old forms** ran once |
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
| **Attach form** fails: *already exists* | **Old forms** didn't match the old form, so **Remove old forms** didn't delete it | Open **Old forms** in the run and compare its output with the attachment's name. It must start with the CR number and *- CM-3* and end in *.pdf* or *.docx* |
| **Delete old form** fails | The **File Identifier** isn't the attachment's Id | Use exactly `item()?['Id']`, and check the action is inside **Remove old forms** |
| The app says the item was *changed by another user* right after a move | The flow attached the form while the request was open | Go back to the board and open the request again |
| *(Option A)* **Convert to PDF** fails or isn't offered | Convert file isn't available in your cloud, or the file isn't in OneDrive | Use the HTML fallback at the end of 4e |
| *(Option A)* The PDF shows `@{…}` or *outputs(…)* text | **Report HTML** was pasted as an expression, or part of it was cut off | Paste the whole of CR-Form-Report.html into Inputs again, as plain text |
| *(Option A)* A box shows ☐ when it should be ☒ | That value in **Values** isn't true | Check **Values** in the run (Show raw outputs). The same fixes apply as for the Word form |
