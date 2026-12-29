# Generated release check: DAFDF040E68D1EA705DCC494354876724673F03181E35920DFFDDDB1A7F999AC
#requires -Version 5.1
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Path,
    [Parameter(Mandatory)][string]$Version,
    [Parameter(Mandatory)][string]$Notes,
    [switch]$RequireTag
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$expected = & "$PSScriptRoot/Test-Changelog.ps1" -Path $Path -Version $Version -RequireTag:$RequireTag
$utf8 = [Text.UTF8Encoding]::new($false,$true)
$actual = [IO.File]::ReadAllText((Get-Item -LiteralPath $Notes).FullName,$utf8).Replace("`r`n","`n").TrimEnd([char]10)
if(![string]::Equals($actual,$expected,[StringComparison]::Ordinal)){
    throw 'Release notes differ from the complete version section.'
}
Write-Output "Verified release notes for $Version."
