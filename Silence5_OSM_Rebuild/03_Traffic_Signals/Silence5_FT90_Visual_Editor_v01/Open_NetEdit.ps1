$ErrorActionPreference = 'Stop'
$bin = 'C:\Program Files (x86)\Eclipse\Sumo\bin\netedit.exe'
$cfg = Join-Path $PSScriptRoot 'Silence5_FT90_Visual.netecfg'
if (-not (Test-Path -LiteralPath $bin -PathType Leaf)) { throw "NetEdit not found: $bin" }
if (-not (Test-Path -LiteralPath $cfg -PathType Leaf)) { throw "NetEdit configuration missing: $cfg" }
Write-Host 'Opening editable research COPY in NetEdit. Source baseline is unchanged.'
& $bin -c $cfg
if ($LASTEXITCODE -ne 0) { throw "NetEdit exited with code $LASTEXITCODE" }