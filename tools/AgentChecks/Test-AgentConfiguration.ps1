#requires -Version 5.1
[CmdletBinding()]
param([switch]$SelfTest)
$ErrorActionPreference='Stop'
$script=if($SelfTest){'test_rules.py'}else{'check_rules.py'}
& python -I -B "$PSScriptRoot/$script"
if($LASTEXITCODE){throw "Agent checks failed ($script)"}
