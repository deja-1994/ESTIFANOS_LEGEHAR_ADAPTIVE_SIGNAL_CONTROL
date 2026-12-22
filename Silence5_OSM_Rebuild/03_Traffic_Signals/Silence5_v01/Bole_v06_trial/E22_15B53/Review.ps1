& {
    $ErrorActionPreference = 'Stop'
    python (Join-Path $PSScriptRoot 'verify.py')
    if ($LASTEXITCODE -ne 0) { throw 'B53 audit failed' }
    Import-Csv (Join-Path $PSScriptRoot 'performance.csv') |
        Format-Table case,right,through,left,uturn,approach,pending_B,stopped_s,passages -AutoSize
    Import-Csv (Join-Path $PSScriptRoot 'check_seeds.csv') |
        Format-Table case,seed,through,left,approach,passages,collisions,teleports -AutoSize
    Import-Csv (Join-Path $PSScriptRoot 'approaches.csv') |
        Where-Object { $_.case -eq 'outer' } |
        Sort-Object { [double]$_.GEH } -Descending | Format-Table -AutoSize
}
