# CM-3 Change Request form

When the Change Authority (or, for an Emergency change, the ECAB) approves a change, the official **CM-3 Change Request** form is filled in from the request and attached to it, without Premium: as the Word form (built by an Office Script) or, if Office Scripts isn't available, as a PDF copy (Option A).

**Build it in this order:**
1. **[Portal-Changes.md](Portal-Changes.md):** the Change Authority conditions box. The other portal changes (form fields, **A6 Systems** list, assignees before the CAB, *Approved with conditions* and *Hold*) are built.
2. **[CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md):** upload the template, add the Office Script, test it, then build the flow.

| File | Purpose |
|---|---|
| [Portal-Changes.md](Portal-Changes.md) | App and SharePoint changes for the form |
| [CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md) | Template, Office Script and the **Change Request – CR form** flow, with tests and troubleshooting |
| [CR-Template.docx](CR-Template.docx) | The CM-3 template with `{{placeholders}}`. Upload it to **Change Templates** on the site |
| [Fill-CR-Template.ts](Fill-CR-Template.ts) | The Office Script (*Fill CR template*) that fills the placeholders and returns the .docx |
| [CR-Form-Report.html](CR-Form-Report.html) | **Option A:** the form as a web page, with `@{…}` values for the flow's **Report HTML** step. Converted to PDF when Office Scripts isn't available |
| [CR-Form-Preview.html](CR-Form-Preview.html) | The Option A layout filled with sample values. Open it in a browser to see how the PDF will look |
| [Build-CRTemplatePlaceholders.ps1](Build-CRTemplatePlaceholders.ps1) | Adds the placeholders to a new version of the official template |
