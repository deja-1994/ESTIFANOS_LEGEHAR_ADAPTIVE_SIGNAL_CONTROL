& {
    $ErrorActionPreference = 'Stop'
    python (Join-Path $PSScriptRoot 'verify.py')
    if ($LASTEXITCODE -ne 0) { throw 'B49 verification failed' }
    Import-Csv (Join-Path $PSScriptRoot 'comparison.csv') |
        Format-Table case, passages, bias, cell_MAE, movement_MAE, pending_cut, GEH_under5, flagged_runs -AutoSize
    Import-Csv (Join-Path $PSScriptRoot 'subsets.csv') |
        Where-Object { $_.subset -eq 'check' } |
        Format-Table case,hour,cell_MAE,movement_MAE,pending_cut,depart_delay_s -AutoSize
    Import-Csv (Join-Path $PSScriptRoot 'cutoff.csv') |
        Where-Object { $_.index -in '26','39','42' } |
        Format-Table case,index,observed,scheduled,carry,pending,upstream,approach_or_connector,hour,residual -AutoSize
}
