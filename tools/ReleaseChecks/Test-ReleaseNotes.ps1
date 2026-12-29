# Generated release check: E3264C18967A99DEC4686B2BEF1D7B6EC2F4AA81C427EC2554661B8751BA4CC1
#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Path,
    [Parameter(Mandatory)][string]$Version,
    [Parameter(Mandatory)][string]$Notes,
    [switch]$Internal,
    [switch]$RequireTag
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$expected = & "$PSScriptRoot/Test-Changelog.ps1" -Path $Path -Internal:$Internal -Version $Version -RequireTag:$RequireTag
$utf8 = [Text.UTF8Encoding]::new($false,$true)
$actual = [IO.File]::ReadAllText((Get-Item -LiteralPath $Notes).FullName,$utf8).Replace("`r`n","`n").TrimEnd([char]10)
if(![string]::Equals($actual,$expected,[StringComparison]::Ordinal)){
    throw 'Release notes differ from the complete version section.'
}
Write-Output "Verified release notes for $Version."
