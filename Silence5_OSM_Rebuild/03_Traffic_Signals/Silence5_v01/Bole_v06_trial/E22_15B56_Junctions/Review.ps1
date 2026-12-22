$ErrorActionPreference = "Stop"
python (Join-Path $PSScriptRoot "verify.py")
if ($LASTEXITCODE -ne 0) { throw "Evidence audit failed" }
Import-Csv (Join-Path $PSScriptRoot "overview.csv") | Format-Table -AutoSize
