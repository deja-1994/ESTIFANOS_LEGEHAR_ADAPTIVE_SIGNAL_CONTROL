$ErrorActionPreference = 'Stop'
$bin = 'C:\Program Files (x86)\Eclipse\Sumo\bin\sumo-gui.exe'
$cfg = Join-Path $PSScriptRoot 'Silence5_FT90_Visual.sumocfg'
if (-not (Test-Path -LiteralPath $bin -PathType Leaf)) { throw "SUMO-GUI not found: $bin" }
if (-not (Test-Path -LiteralPath $cfg -PathType Leaf)) { throw "Simulation configuration missing: $cfg" }
Write-Host 'Opening 0-5400s visual SUMO-GUI simulation using local COPIES. No output files are overwritten.'
& $bin -c $cfg
if ($LASTEXITCODE -ne 0) { throw "SUMO-GUI exited with code $LASTEXITCODE" }