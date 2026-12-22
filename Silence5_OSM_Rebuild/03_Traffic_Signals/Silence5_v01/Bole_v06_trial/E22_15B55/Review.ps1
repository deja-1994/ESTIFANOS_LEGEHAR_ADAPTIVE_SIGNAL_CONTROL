$ErrorActionPreference = "Stop"
python (Join-Path $PSScriptRoot "verify.py")
if ($LASTEXITCODE -ne 0) { throw "B55 verification failed" }
foreach ($table in @("static","comparison","performance","links")) {
    Write-Host $table -ForegroundColor Cyan
    Import-Csv (Join-Path $PSScriptRoot "$table.csv") | Format-Table -AutoSize
}
Import-Csv (Join-Path $PSScriptRoot "insertion.csv") |
    Where-Object { [double]$_.pending_main -ge 5 } |
    Format-Table -AutoSize
$Runs = @(Import-Csv (Join-Path $PSScriptRoot "results.csv"))
$Failed = @($Runs | Where-Object {
    [int]$_.loaded -ne [int]$_.arrived_end -or
    [int]$_.running_end -ne 0 -or [int]$_.pending_end -ne 0 -or
    [int]$_.discarded -ne 0 -or [int]$_.collisions -ne 0 -or
    [int]$_.teleports -ne 0 -or [int]$_.braking -ne 0 -or
    [int]$_.emergency_stops -ne 0
})
Write-Host "Total simulations $($Runs.Count)"
Write-Host "Flagged simulations $($Failed.Count)"
if ($Runs.Count -ne 25 -or $Failed.Count -gt 0) { throw "Review results.csv" }
