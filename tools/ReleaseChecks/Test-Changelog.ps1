# Generated release check: A8F7DD6B46484C1BA72A1E8A8FE5C71C38582A1C940F59C73420D3486726D792
#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Path,
    [switch]$Internal,
    [switch]$RequireTag,
    [string]$Version
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$utf8 = [Text.UTF8Encoding]::new($false,$true)
$source = [IO.File]::ReadAllText((Get-Item -LiteralPath $Path).FullName,$utf8).Replace("`r`n","`n")

function Test-Entries([string]$Body, [string]$Label) {
    $lines = $Body.TrimEnd() -split "`n"
    foreach($line in $lines){
        if($line -cnotmatch '^- \*\*(Added|Changed|Fixed|Removed|Docs|Tested|Known issue):\*\* \S.*$'){
            throw "$Label - expected a categorized entry on each line without blank lines."
        }
        $Matches[1]
    }
}
function Test-Content([string]$Body, [string]$Label) {
    if($Body -match '(?im)<!--|\b(?:TODO|FIXME|TBD)\b|(?:^|\s)(?:internal note|interne Notiz|prompt|Auftragsnummer)\s*[:#]|\b[A-Z]:[\\/]|\\\\[a-z0-9_.-]+\\|/(?:home|Users)/[^/]+/|(?:github_pat_|gh[pousr]_)[\w-]{10,}|(?:password|secret|api[_-]?key|token)\s*[:=]\s*\S+|BEGIN [A-Z ]*PRIVATE KEY'){
        throw "$Label - review potential internal content, private paths or credentials."
    }
    if($Internal){
        $null = Test-Entries $Body $Label
        return
    }
    if($Body -cnotmatch '(?s)\A### English\n\n(.+?)\n\n### Deutsch\n\n(.+)\z'){
        throw "$Label - expected English and Deutsch sections in that order."
    }
    $english,$german = $Matches[1],$Matches[2]
    $en = @(Test-Entries $english "$Label English")
    $de = @(Test-Entries $german "$Label Deutsch")
    if(($en -join '|') -cne ($de -join '|')){throw "$Label - category count or order differs."}
}

if($RequireTag){
    if($Version -cnotmatch '^v[0-9]+\.[0-9]+\.[0-9]+$'){throw 'Invalid version tag'}
    $file = Get-Item -LiteralPath $Path
    $commit = git -C $file.DirectoryName rev-parse --verify "refs/tags/$Version^{commit}"
    if($LASTEXITCODE -or !$commit){throw 'Version tag missing'}
    $head = git -C $file.DirectoryName rev-parse HEAD
    if($LASTEXITCODE -or $head -cne $commit){throw 'Checkout does not match tag'}
    git -C $file.DirectoryName ls-files --error-unmatch -- $file.Name | Out-Null
    if($LASTEXITCODE){throw 'Changelog is not tracked'}
    git -C $file.DirectoryName diff --quiet $commit -- $file.Name
    if($LASTEXITCODE){throw 'Changelog differs from tagged commit'}
}

# The reviewed historical suffix may contain older formats. Never exempt new text.
$boundary = $source.Length
$history = Join-Path $PSScriptRoot 'History.sha256'
if(Test-Path -LiteralPath $history){
    if($Internal){throw 'Internal mode is unavailable for published bilingual history.'}
    $record = [IO.File]::ReadAllText($history,$utf8).Trim()
    if($record -cnotmatch '^([A-F0-9]{64}) (v\d+\.\d+\.\d+)(?: ([A-F0-9]{64}))?$'){throw 'Invalid history record'}
    $expected,$first = $Matches[1],$Matches[2]
    # Some historical tags predate editorial corrections in the working branch.
    if($RequireTag -and $Version -ceq $first -and $Matches.ContainsKey(3)){$expected=$Matches[3]}
    $boundary = $source.IndexOf("## [$first] - ",[StringComparison]::Ordinal)
    if($boundary -lt 0){throw 'Missing published history'}
    $hash = [Security.Cryptography.SHA256]::Create()
    try{
        $actual = [BitConverter]::ToString($hash.ComputeHash($utf8.GetBytes($source.Substring($boundary)))).Replace('-','')
    }finally{$hash.Dispose()}
    if($actual -cne $expected){throw 'Published history differs from the reviewed baseline'}
}
$sections = [regex]::Matches($source,'(?ms)^##[ \t]+([^\n]*)\n(.*?)(?=^##[ \t]+|\z)')
if(!$sections.Count -or $sections[0].Groups[1].Value -cne '[Unreleased]'){throw 'Expected Unreleased first'}
$previous = $null
$found = $false
$seen = @{}
foreach($section in $sections){
    $heading = $section.Groups[1].Value
    $raw = $section.Groups[2].Value
    $body = $raw.TrimEnd().TrimStart([char]10)
    $legacy = $section.Index -ge $boundary
    if($legacy -and $heading -cmatch '^\d{4}-\d{2}-\d{2}$'){continue}
    if($section.Index -eq $sections[0].Index){
        if(!$body){continue}
    }else{
        if($heading -cnotmatch '^\[(v(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*))\] - (\d{4}-\d{2}-\d{2})$'){
            throw 'Invalid or duplicate section heading. Expected [vX.Y.Z] - YYYY-MM-DD.'
        }
        $tag,$date = $Matches[1],$Matches[2]
        $null = [datetime]::ParseExact($date,'yyyy-MM-dd',[Globalization.CultureInfo]::InvariantCulture)
        $number = [version]$tag.Substring(1)
        if($seen.ContainsKey($tag) -or ($previous -and $number -ge $previous)){throw "Duplicate or misordered version: $tag"}
        $seen[$tag]=$true
        $previous=$number
        if(!$body){throw "Empty section: $tag"}
        if($tag -ceq $Version){$found=$true; $selected=$body}
    }
    if(!$legacy){
        if(!$raw.StartsWith("`n") -or ($section.Index+$section.Length -lt $source.Length -and !$raw.EndsWith("`n`n"))){
            throw 'Keep blank lines around headings and lists.'
        }
        Test-Content $body $heading
    }
}
if($Version){
    if(!$found){throw 'Requested version missing'}
    if(!$Internal -and ($selected -cnotmatch '(?s)\A### English\s+\S.*?\n### Deutsch\s+\S' -or
        [regex]::Matches($selected,'(?m)^### ').Count -ne 2)){throw 'Incomplete bilingual release notes'}
    return $selected
}
Write-Verbose "Validated $($seen.Count) version sections and Unreleased."
