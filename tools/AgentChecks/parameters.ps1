#requires -Version 5.1
# Read declarations only. Never source or execute a documented command.
$ErrorActionPreference='Stop'
$files=ConvertFrom-Json -InputObject ([Console]::In.ReadToEnd())
$result=@{}
foreach($path in $files){
    $tokens=$errors=$null
    $tree=[Management.Automation.Language.Parser]::ParseFile($path,[ref]$tokens,[ref]$errors)
    if($errors -or !$tree.ParamBlock){continue}
    $names=@($tree.ParamBlock.Parameters | ForEach-Object {$_.Name.VariablePath.UserPath})
    if(($tree.ParamBlock.Attributes | ForEach-Object {$_.Extent.Text}) -match 'SupportsShouldProcess\s*(=\s*\$true)?\s*[,)]'){
        $names+=@('WhatIf','Confirm')
    }
    $result[$path]=$names
}
ConvertTo-Json -InputObject $result -Compress
