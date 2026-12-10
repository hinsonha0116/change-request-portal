<#
.SYNOPSIS
    Adds {{placeholders}} to the CM-3 Change Request Word template, so the
    "Change Request - CR form" flow can fill it in (see CR-Form-Flow-Guide.md).

.DESCRIPTION
    Replaces each bracketed hint (e.g. "[CR-YYYY-NNN]") with a placeholder
    (e.g. "{{CRNumber}}") and each empty box (☐) with a checkbox placeholder
    (e.g. "{{chkHardware}}"). Filled-in values lose the grey italic hint style.
    Everything else in the document - layout, header, footer, label - is kept.

    Run it again on a fresh copy of the template if the template changes.
    You can also add or move placeholders by hand in Word: just type {{Name}}.

.EXAMPLE
    ./Build-CRTemplatePlaceholders.ps1 -Template "$HOME\Downloads\CR_Change_Request_Template 1.docx" -OutFile ".\CR-Template.docx"
#>
param(
    [Parameter(Mandatory)] [string] $Template,
    [Parameter(Mandatory)] [string] $OutFile
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem

$box = [char]0x2610   # ☐

# In document order. Each pair replaces the FIRST remaining match, so repeated
# hints such as "[DD MMM YYYY]" are numbered by where they appear.
$map = @(
    # 1 Identification
    @('[CR-YYYY-NNN]', '{{CRNumber}}'),
    @('[DD MMM YYYY]', '{{DateOpened}}'),
    @('[Official system name — match A665 roster]', '{{SystemName}}'),
    @('[eMASS ID or local record]', '{{eMASS}}'),
    @('[e.g., U-A SUADS]', '{{SystemAcronym}}'),
    @('[ATO / IATT / other + ATD if known]', '{{AuthStatus}}'),
    @('[Name, office, role]', '{{Originator}}'),
    @('[Phone / .mil email]', '{{OriginatorContact}}'),
    @('[Name — CM-4 signer on the NSI/SIA]', '{{ISSM}}'),
    @('[Name — typical CCB Chair]', '{{ProgramManager}}'),
    @('[One line — what is being requested, not the risk finding]', '{{Title}}'),
    # 2 Type and priority
    @("$box  Hardware", '{{chkHardware}}  Hardware'),
    @("$box  Software", '{{chkSoftware}}  Software'),
    @("$box  Firmware", '{{chkFirmware}}  Firmware'),
    @("$box  Network", '{{chkNetwork}}  Network'),
    @("$box  Architecture", '{{chkArchitecture}}  Architecture'),
    @("$box  Documentation", '{{chkDocumentation}}  Documentation'),
    @("$box  Personnel", '{{chkPersonnel}}  Personnel'),
    @("$box  Other", '{{chkOther}}  Other'),
    @('[specify]', '{{OtherType}}'),
    @("$box  Routine", '{{chkRoutine}}  Routine'),
    @("$box  Urgent", '{{chkUrgent}}  Urgent'),
    @("$box  Emergency / IAVA", '{{chkEmergency}}  Emergency / IAVA'),
    @("$box  Yes", '{{chkTempYes}}  Yes'),
    @("$box  No", '{{chkTempNo}}  No'),
    @('[DD MMM YYYY – DD MMM YYYY]', '{{TempWindow}}'),
    @("$box  To be classified", '{{chkPathTBC}}  To be classified'),
    @("$box  NSI", '{{chkPathNSI}}  NSI'),
    @("$box  SIA Required", '{{chkPathSIA}}  SIA Required'),
    @("$box  Emergency / Expedited", '{{chkPathEmergency}}  Emergency / Expedited'),
    # 3 From / To / Why
    @('[What is currently authorized', '{{From}}'),
    @('[What will be different after implementation', '{{To}}'),
    @('[IAVA / sustainment', '{{Why}}'),
    # 4 Scope: one row, repeated by the script for each scope item (row 2 is removed below)
    @('[CI name]', '{{Scope.Item}}'),
    @('[Make / model / version / FW family]', '{{Scope.Baseline}}'),
    @('[What will differ]', '{{Scope.Change}}'),
    @('[None, or name the far-end system', '{{OtherScope}}'),
    # 5 Implementation
    @('[Name — authorized privileged user per CM Plan]', '{{Implementer}}'),
    @('[Office / role]', '{{ImplementerOrg}}'),
    @('[DD MMM YYYY]', '{{WindowBegin}}'),
    @('[DD MMM YYYY]', '{{WindowEnd}}'),
    @('[How the approved baseline is restored', '{{Rollback}}'),
    # 6 Approval
    @('[Name / signature]', '{{OriginatorName}}'),
    @('[DD MMM YYYY]', '{{SubmittedDate}}'),
    @("$box  ISSM", '{{chkApproverISSM}}  ISSM'),
    @("$box  Program Manager", '{{chkApproverPM}}  Program Manager'),
    @('[Name / signature]', '{{ApproverName}}'),
    @('[DD MMM YYYY]', '{{ApprovedDate}}'),
    @("$box  Approved as requested", '{{chkApproved}}  Approved as requested'),
    @("$box  Approved with conditions", '{{chkApprovedConditions}}  Approved with conditions'),
    @("$box  Disapproved", '{{chkDisapproved}}  Disapproved'),
    @("$box  Hold", '{{chkHold}}  Hold'),
    @('[Binding conditions', '{{Conditions}}')
)

$out = if ([IO.Path]::IsPathRooted($OutFile)) { $OutFile } else { [IO.Path]::GetFullPath((Join-Path (Get-Location) $OutFile)) }
Copy-Item -LiteralPath $Template -Destination $out -Force
$zip = [IO.Compression.ZipFile]::Open($out, 'Update')
try {
    $entry = $zip.GetEntry('word/document.xml')
    $sr = New-Object IO.StreamReader($entry.Open(), [Text.Encoding]::UTF8)
    $xml = New-Object Xml.XmlDocument
    $xml.PreserveWhitespace = $true
    $xml.LoadXml($sr.ReadToEnd()); $sr.Close()
    $ns = New-Object Xml.XmlNamespaceManager($xml.NameTable)
    $W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
    $ns.AddNamespace('w', $W)
    # Scope: drop the second item row ("[CI name or N/A]"); the script repeats the first
    foreach ($tr in @($xml.SelectNodes('//w:body//w:tr', $ns))) {
        if ($tr.InnerText.Contains('[CI name or N/A]')) { [void]$tr.ParentNode.RemoveChild($tr) }
    }
    $paras = @($xml.SelectNodes('//w:body//w:p', $ns))

    # Paragraph text, with each character traced back to its w:t node, so a
    # match can span several runs (Word splits text wherever formatting or
    # spell-check marks change).
    function Get-ParaMap($p) {
        $chars = New-Object System.Collections.ArrayList
        $sb = New-Object Text.StringBuilder
        foreach ($t in $p.SelectNodes('.//w:t', $ns)) {
            $s = $t.InnerText
            for ($k = 0; $k -lt $s.Length; $k++) { [void]$chars.Add(@($t, $k)); [void]$sb.Append($s[$k]) }
        }
        return @{ Text = $sb.ToString(); Chars = $chars }
    }

    $missing = @()
    foreach ($pair in $map) {
        $find, $repl = $pair
        $hit = $null
        foreach ($p in $paras) {
            $m = Get-ParaMap $p
            $i = $m.Text.IndexOf($find)
            if ($i -ge 0) { $hit = @{ Para = $p; Map = $m; Start = $i }; break }
        }
        if (-not $hit) { $missing += $find; continue }

        $m = $hit.Map; $i = $hit.Start
        $len = $find.Length
        if ($find.StartsWith('[')) {
            # a hint: replace it up to its closing bracket (or the end of the paragraph)
            $close = $m.Text.IndexOf(']', $i)
            $len = if ($close -ge 0) { $close - $i + 1 } else { $m.Text.Length - $i }
        }

        # group the matched characters by node, then rewrite each node
        $first = $m.Chars[$i][0]
        $cut = @{}
        for ($k = $i; $k -lt $i + $len; $k++) {
            $node, $off = $m.Chars[$k]
            if (-not $cut.ContainsKey($node)) { $cut[$node] = New-Object System.Collections.ArrayList }
            [void]$cut[$node].Add($off)
        }
        foreach ($node in @($cut.Keys)) {
            $offs = $cut[$node]; $s = $node.InnerText
            $a = $offs[0]; $b = $offs[$offs.Count - 1]
            $ins = if ($node -eq $first) { $repl } else { '' }
            $node.InnerText = $s.Substring(0, $a) + $ins + $s.Substring($b + 1)
            $node.SetAttribute('xml:space', 'preserve')
        }

        if ($find.StartsWith('[')) {
            # filled values in black, not the grey italic hint style
            $rPr = $first.ParentNode.SelectSingleNode('w:rPr', $ns)
            if ($rPr) {
                foreach ($tag in 'w:i', 'w:iCs') { $n = $rPr.SelectSingleNode($tag, $ns); if ($n) { [void]$rPr.RemoveChild($n) } }
                $col = $rPr.SelectSingleNode('w:color', $ns); if ($col) { [void]$col.SetAttribute('val', $W, '000000') }
            }
        }
    }

    # Scope: number the repeated row ("1" in its first cell becomes {{Scope.No}})
    foreach ($tr in @($xml.SelectNodes('//w:body//w:tr', $ns))) {
        if (-not $tr.InnerText.Contains('{{Scope.Item}}')) { continue }
        $num = $tr.SelectSingleNode('w:tc[1]//w:t', $ns)
        if ($num -and $num.InnerText.Trim() -eq '1') { $num.InnerText = '{{Scope.No}}' }
        else { $missing += 'the "1" in the first Scope row' }
    }

    $leftBoxes = @($xml.SelectNodes('//w:body//w:t', $ns) | Where-Object { $_.InnerText.Contains([string]$box) }).Count
    $leftHints = @($paras | ForEach-Object { (Get-ParaMap $_).Text } | Where-Object { $_ -match '\[[^\]]{3,}\]?' })
    $entry.Delete()
    $new = $zip.CreateEntry('word/document.xml')
    $sw = New-Object IO.StreamWriter($new.Open(), (New-Object Text.UTF8Encoding($false)))
    $sw.Write($xml.OuterXml); $sw.Close()
} finally { $zip.Dispose() }

if ($missing) { Write-Warning ("Not found (check the template wording): " + ($missing -join ' | ')) }
if ($leftBoxes) { Write-Warning "$leftBoxes text run(s) still contain an empty box." }
if ($leftHints) { Write-Warning ("Hints left: " + ($leftHints -join ' | ')) }
Write-Host "Saved $out" -ForegroundColor Green
