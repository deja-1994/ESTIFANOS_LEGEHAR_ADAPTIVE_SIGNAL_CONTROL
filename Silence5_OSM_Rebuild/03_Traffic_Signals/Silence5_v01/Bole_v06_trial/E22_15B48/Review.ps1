& {
    $ErrorActionPreference = "Stop"
    python (Join-Path $PSScriptRoot "audit.py")
    if ($LASTEXITCODE -ne 0) { throw "B48 audit failed" }
    Import-Csv (Join-Path $PSScriptRoot "comparison.csv") | Format-Table case,main,pre,passages,bias,cell_MAE,GEH_under5,flagged_runs -AutoSize
    Import-Csv (Join-Path $PSScriptRoot "approaches.csv") | Where-Object { $_.case -eq 'coupled' } | Sort-Object { [double]$_.GEH } -Descending | Format-Table -AutoSize
}
