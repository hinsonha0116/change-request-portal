<#
.SYNOPSIS
    Creates the SharePoint lists that back the Change Request Power App.

.DESCRIPTION
    Creates two lists on the target site:
      - "Change Requests"         : one item per change request (the tickets)
      - "Change Request History"  : audit trail of every stage move

    Requires PnP.PowerShell 3.x (PowerShell 7.4+) and an Entra ID app registration
    for PnP (see https://pnp.github.io/powershell/articles/registerapplication.html).

.EXAMPLE
    ./Provision-ChangeRequestLists.ps1 -SiteUrl "https://contoso.sharepoint.com/sites/ITChange" -ClientId "00000000-0000-0000-0000-000000000000"
#>
param(
    [Parameter(Mandatory)] [string] $SiteUrl,
    [Parameter(Mandatory)] [string] $ClientId
)

$ErrorActionPreference = 'Stop'

if (-not (Get-Module -ListAvailable -Name PnP.PowerShell)) {
    Install-Module PnP.PowerShell -Scope CurrentUser -Force
}

Connect-PnPOnline -Url $SiteUrl -ClientId $ClientId -Interactive

$Stages = @(
    'Requested',
    'Technical Review Board',
    'Emergency CAB',             # Emergency changes only
    'Change Advisory Board',
    'Change Authority',
    'Implementation',
    'PIR',                       # post-implementation review (was 'Review')
    'Close'
)

function Add-ListIfMissing([string] $Title) {
    if (-not (Get-PnPList -Identity $Title -ErrorAction SilentlyContinue)) {
        New-PnPList -Title $Title -Template GenericList -OnQuickLaunch | Out-Null
        Write-Host "Created list '$Title'"
    } else {
        Write-Host "List '$Title' already exists - adding any missing columns"
    }
}

function Add-FieldIfMissing {
    param(
        [string]   $List,
        [string]   $Name,
        [string]   $Type,
        [string[]] $Choices,
        [string]   $Default,
        [switch]   $Required
    )
    if (Get-PnPField -List $List -Identity $Name -ErrorAction SilentlyContinue) {
        # Keep choice lists in sync when the script is re-run against an existing list
        if ($Choices) {
            Set-PnPField -List $List -Identity $Name -Values @{ Choices = $Choices } | Out-Null
            Write-Host "  ~ $Name choices updated"
        }
        return
    }

    $params = @{
        List             = $List
        DisplayName      = $Name
        InternalName     = $Name
        Type             = $Type
        AddToDefaultView = $true
    }
    if ($Choices)  { $params.Choices  = $Choices }
    if ($Required) { $params.Required = $true }
    Add-PnPField @params | Out-Null

    # Plain-text multi-line fields behave best in Power Apps
    if ($Type -eq 'Note') {
        Set-PnPField -List $List -Identity $Name -Values @{ RichText = $false } | Out-Null
    }
    if ($Default) {
        Set-PnPField -List $List -Identity $Name -Values @{ DefaultValue = $Default } | Out-Null
    }
    Write-Host "  + $Name ($Type)"
}

# ---------------------------------------------------------------- Change Requests
$cr = 'Change Requests'
Add-ListIfMissing $cr

# "Title" already exists on every list - it is used as the change title.
# Choice values below must match the app's choice lists (App.Formulas) exactly.
Add-FieldIfMissing $cr 'Stage'              Choice   -Choices $Stages -Default 'Requested' -Required
Add-FieldIfMissing $cr 'A6Program'          Text
Add-FieldIfMissing $cr 'DSN'                Text
Add-FieldIfMissing $cr 'RequestedBy'        Text
Add-FieldIfMissing $cr 'RequesterEmail'     Text
Add-FieldIfMissing $cr 'SubmittedBy'        Text   # sign-in email of whoever submitted the request
Add-FieldIfMissing $cr 'CRNumber'           Text   # CR-2026-001: year + count, set by the app on submit
Add-FieldIfMissing $cr 'Category'           Choice   -Choices 'Hardware','Software','Network'
Add-FieldIfMissing $cr 'ChangeType'         Choice   -Choices 'Standard','Normal','Emergency'   # Informational retired; old items keep it
Add-FieldIfMissing $cr 'Description'        Note
Add-FieldIfMissing $cr 'Priority'           Choice   -Choices '4 - Low','3 - Moderate','2 - High','1 - Critical'
Add-FieldIfMissing $cr 'Risk'               Choice   -Choices '3 - Moderate','2 - High','1 - Critical'
Add-FieldIfMissing $cr 'Impact'             Choice   -Choices '3 - Moderate','2 - High','1 - Critical'
Add-FieldIfMissing $cr 'FormResponseId'     Number
# Rollback plan PDF and other uploads are stored as list-item attachments (enabled by default).
Add-FieldIfMissing $cr 'PlannedStart'       DateTime
Add-FieldIfMissing $cr 'PlannedEnd'         DateTime
Add-FieldIfMissing $cr 'Assignee'           UserMulti   # one or more implementers

# Request details added on the New Request screen
Add-FieldIfMissing $cr 'ImpactDetails'      Note
Add-FieldIfMissing $cr 'Justification'      Note
Add-FieldIfMissing $cr 'Location'           Text
Add-FieldIfMissing $cr 'AffectedSystems'    Text
Add-FieldIfMissing $cr 'OutageExpected'     Boolean  -Default '0'   # Yes/No, defaults to No
Add-FieldIfMissing $cr 'OutageDuration'     Text

# Configuration items, by category (Software or Hardware), for the CMDB tasker
Add-FieldIfMissing $cr 'SoftwareName'       Text
Add-FieldIfMissing $cr 'CurrentVersion'     Text
Add-FieldIfMissing $cr 'NewVersion'         Text
Add-FieldIfMissing $cr 'HardwareMake'       Text
Add-FieldIfMissing $cr 'HardwareModel'      Text
Add-FieldIfMissing $cr 'SerialNumbers'      Note       # one per line
Add-FieldIfMissing $cr 'NewSerialNumbers'   Note       # replacements, one per line
Add-FieldIfMissing $cr 'CMDBUpdated'        Boolean  -Default '0'   # ticked once the HW or SW managers have updated the CMDB

# CM-3 Change Request form (see CR-Form/CR-Form-Flow-Guide.md)
Add-FieldIfMissing $cr 'CRChangeTypes'      Text       # ticked form change types, e.g. "Hardware; Firmware / IOS / OS"
Add-FieldIfMissing $cr 'CRChangeTypeOther'  Text
Add-FieldIfMissing $cr 'RequestedPath'      Choice   -Choices 'To be classified','NSI (zero-impact only)','SIA Required','Emergency / Expedited SIA' -Default 'To be classified'
Add-FieldIfMissing $cr 'TemporaryChange'    Boolean  -Default '0'   # temporary / test / demo
Add-FieldIfMissing $cr 'TemporaryStart'     DateTime
Add-FieldIfMissing $cr 'TemporaryEnd'       DateTime
Add-FieldIfMissing $cr 'Baseline'           Note       # "From": the current approved baseline
Add-FieldIfMissing $cr 'BackoutPlan'        Note       # rollback / back-out, required before the CAB

# Technical Review Board stage (Normal changes only)
Add-FieldIfMissing $cr 'TRBDecision'        Choice   -Choices 'Pending','Approved','Needs changes','Rejected' -Default 'Pending'
Add-FieldIfMissing $cr 'TRBNotes'           Note
Add-FieldIfMissing $cr 'TRBRollbackReviewed' Boolean -Default '0'
Add-FieldIfMissing $cr 'TRBTested'          Boolean  -Default '0'
Add-FieldIfMissing $cr 'TRBSecurityReviewed' Boolean -Default '0'

# Emergency CAB stage (Emergency changes only; CAB members decide)
Add-FieldIfMissing $cr 'ECABDecision'       Choice   -Choices 'Pending','Approved','Approved with conditions','Hold','Rejected' -Default 'Pending'
Add-FieldIfMissing $cr 'ECABNotes'          Note

# Change Advisory Board stage
Add-FieldIfMissing $cr 'CABDecision'        Choice   -Choices 'Pending','Approved','Approved with conditions','Hold','Rejected' -Default 'Pending'
Add-FieldIfMissing $cr 'CABNotes'           Note
Add-FieldIfMissing $cr 'CABApprover'        User       # who approved at the CAB (or ECAB)

# Change Authority stage
Add-FieldIfMissing $cr 'AuthorityDecision'  Choice   -Choices 'Pending','Approved','Rejected' -Default 'Pending'
Add-FieldIfMissing $cr 'AuthorityNotes'     Note
Add-FieldIfMissing $cr 'AuthorityApprover'  User       # who approved at Change Authority

# Implementation stage
Add-FieldIfMissing $cr 'ImplementationNotes' Note
Add-FieldIfMissing $cr 'ImplementationComplete' Boolean -Default '0'   # set by the Completed button
Add-FieldIfMissing $cr 'ActualStart'        DateTime
Add-FieldIfMissing $cr 'ActualEnd'          DateTime

# Review / Close stages
Add-FieldIfMissing $cr 'ReviewOutcome'      Choice   -Choices 'Successful','Successful with issues','Failed','Rolled back','Rejected'
Add-FieldIfMissing $cr 'ReviewNotes'        Note
Add-FieldIfMissing $cr 'ClosedDate'         DateTime

# ---------------------------------------------------------------- History (audit)
$hist = 'Change Request History'
Add-ListIfMissing $hist

Add-FieldIfMissing $hist 'RequestID' Number -Required
Add-FieldIfMissing $hist 'FromStage' Text
Add-FieldIfMissing $hist 'ToStage'   Text
Add-FieldIfMissing $hist 'Comment'   Note

# The app writes "CR-00012" into Title, so show it as "CR Number" (internal name stays Title)
Set-PnPField -List $hist -Identity 'Title' -Values @{ Title = 'CR Number' } | Out-Null

# ---------------------------------------------------------------- A6 Systems
# One row per A6 program (Title = the program name exactly as the app lists it).
# The CR form flow reads eMASS ID, acronym, ATO status, ISSM and PM from here.
$sys = 'A6 Systems'
Add-ListIfMissing $sys
Set-PnPField -List $sys -Identity 'Title' -Values @{ Title = 'System name' } | Out-Null
Add-FieldIfMissing $sys 'Acronym'             Text
Add-FieldIfMissing $sys 'eMASSID'             Text
Add-FieldIfMissing $sys 'AuthorizationStatus' Text
Add-FieldIfMissing $sys 'ISSM'                User
Add-FieldIfMissing $sys 'ProgramManager'      User
Add-FieldIfMissing $sys 'Active'              Boolean  -Default '1'

# Index columns the app filters on so queries stay fast as the lists grow
Set-PnPField -List $cr   -Identity 'Stage'     -Values @{ Indexed = $true } | Out-Null
Set-PnPField -List $cr   -Identity 'PlannedStart' -Values @{ Indexed = $true } | Out-Null   # used by the calendar
Set-PnPField -List $cr   -Identity 'CRNumber'  -Values @{ Indexed = $true } | Out-Null   # app finds this year's last number
Set-PnPField -List $hist -Identity 'RequestID' -Values @{ Indexed = $true } | Out-Null

# ---------------------------------------------------------------- Rollback template
# Publish the fillable PDF so the app button and the form can link to it.
$template = Join-Path $PSScriptRoot 'Rollback-Plan-Template.pdf'
if (Test-Path $template) {
    Resolve-PnPFolder -SiteRelativePath 'Shared Documents/Change Templates' | Out-Null
    $file = Add-PnPFile -Path $template -Folder 'Shared Documents/Change Templates'
    $siteRoot = $SiteUrl -replace '(https://[^/]+).*', '$1'
    Write-Host "`nRollback template uploaded: $siteRoot$($file.ServerRelativeUrl)" -ForegroundColor Cyan
    Write-Host 'Use this URL for RollbackTemplateUrl in the app and in the form question subtitle.'
}

Write-Host "`nDone. Lists are ready at $SiteUrl" -ForegroundColor Green
