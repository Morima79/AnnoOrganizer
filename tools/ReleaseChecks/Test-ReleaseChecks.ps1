# Generated release check: F04CD97B3DC90474D1E80DFCC4EDBA5C77BE4ABB5063568382B800E9D6BDECC1
#requires -Version 5.1
[CmdletBinding()]
param()
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$base=(Resolve-Path -LiteralPath $env:TEMP).ProviderPath
foreach($path in @($env:OneDrive,$env:OneDriveConsumer,$env:OneDriveCommercial,'D:\OneDrive',(Split-Path (Split-Path $PSScriptRoot)))){
    if($path -and $base.StartsWith($path,[StringComparison]::OrdinalIgnoreCase)){throw "Unsafe temp: $base"}
}
for($d=Get-Item -LiteralPath $base;$d;$d=$d.Parent){
    if($d.Attributes -band [IO.FileAttributes]::ReparsePoint){throw "Redirect: $d"}
}
$work=Join-Path $base ('release-checks-'+[guid]::NewGuid())
$log=Join-Path $work 'CHANGELOG.md'
$notes=Join-Path $work 'notes.md'
$utf8=[Text.UTF8Encoding]::new($false)
function Assert-Invalid([string]$Data){
    [IO.File]::WriteAllText($log,$Data,$utf8)
    try{ & "$work/Test-Changelog.ps1" -Path $log }catch{return}
    throw 'Invalid changelog accepted'
}
try{
    New-Item -ItemType Directory -Path $work | Out-Null
    foreach($file in 'Test-Changelog.ps1','Test-ReleaseNotes.ps1'){
        Copy-Item -LiteralPath "$PSScriptRoot/$file" -Destination $work
    }
    $body="### English`n`n- **Fixed:** First`n- **Docs:** Second`n`n### Deutsch`n`n- **Fixed:** Eins`n- **Docs:** Zwei"
    $good="# Changelog`n`n## [Unreleased]`n`n## [v1.0.1] - 2024-02-29`n`n$body`n`n## [v1.0.0] - 2024-01-01`n`n$body`n"
    [IO.File]::WriteAllText($log,$good,$utf8)
    [IO.File]::WriteAllText($notes,$body.Replace("`n","`r`n"),$utf8)
    & "$work/Test-ReleaseNotes.ps1" -Path $log -Version v1.0.1 -Notes $notes
    [IO.File]::AppendAllText($notes,'extra')
    $failed=$false
    try{& "$work/Test-ReleaseNotes.ps1" -Path $log -Version v1.0.1 -Notes $notes}catch{$failed=$true}
    if(!$failed){throw 'Extra notes accepted'}
    foreach($pair in @(
        @('v1.0.0','v1.0.1'),@('v1.0.0','v1.0.2'),@('2024-02','2023-02'),
        @('### Deutsch','### English'),@('**Docs:** Zwei','**Fixed:** Zwei'),
        @('**Docs:**','**Docs**:'),@('**Fixed:**','**Unknown:**'),@("First`n-","First`n`n-"),
        @('First','TODO'),@('First','X:\Example\Folder'),@('First',('token'+'=example')),
        @($body,''),@('Unreleased','unreleased')
    )){Assert-Invalid ($good.Replace($pair[0],$pair[1]))}
    $internalBody='- **Fixed:** Korrektur'
    $internalLog=$good.Replace($body,$internalBody)
    Assert-Invalid $internalLog
    [IO.File]::WriteAllText($notes,$internalBody,$utf8)
    & "$work/Test-ReleaseNotes.ps1" -Path $log -Version v1.0.1 -Notes $notes -Internal
    [IO.File]::AppendAllText($notes,'extra')
    $failed=$false
    try{& "$work/Test-ReleaseNotes.ps1" -Path $log -Version v1.0.1 -Notes $notes -Internal}catch{$failed=$true}
    if(!$failed){throw 'Different internal notes accepted'}
    'Release validation tests passed.'
}finally{
    if((Test-Path -LiteralPath $work) -and (Resolve-Path -LiteralPath $work).Path -eq $work -and
        (Split-Path $work -Parent) -eq $base -and !(Get-Item $work).LinkType -and
        !(Get-ChildItem $work -Force -Recurse -Attributes ReparsePoint)){
        Remove-Item -LiteralPath $work -Recurse -Force
    }
}
