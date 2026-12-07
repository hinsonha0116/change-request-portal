# CM-3 Change Request form

When the CAB (or ECAB) approves a change, the official **CM-3 Change Request** Word form is filled in from the request and attached to it. It doesn't need Premium: an Office Script builds the .docx.

**Build it in this order:**
1. **[Portal-Changes.md](Portal-Changes.md):** the fields the form needs (the **A6 Systems** list is on hold), assignees picked before the CAB, and *Approved with conditions* and *Hold* as board decisions.
2. **[CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md):** upload the template, add the Office Script, test it, then build the flow.

| File | Purpose |
|---|---|
| [Portal-Changes.md](Portal-Changes.md) | App and SharePoint changes for the form |
| [CR-Form-Flow-Guide.md](CR-Form-Flow-Guide.md) | Template, Office Script and the **Change Request – CR form** flow, with tests and troubleshooting |
| [CR-Template.docx](CR-Template.docx) | The CM-3 template with `{{placeholders}}`. Upload it to **Change Templates** on the site |
| [Fill-CR-Template.ts](Fill-CR-Template.ts) | The Office Script (*Fill CR template*) that fills the placeholders and returns the .docx |
| [Build-CRTemplatePlaceholders.ps1](Build-CRTemplatePlaceholders.ps1) | Adds the placeholders to a new version of the official template |
