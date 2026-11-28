$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$cmd = Get-Command kicad-cli -ErrorAction SilentlyContinue
if ($cmd) { $cli = $cmd.Source } else {
    $cli = "$env:ProgramFiles\KiCad\10.0\bin\kicad-cli.exe"
    if (!(Test-Path $cli)) { throw 'Install KiCad 10 (free) or add kicad-cli to PATH.' }
}
& $cli version
& $cli sch erc --exit-code-violations --severity-all -o validation/native-erc.rpt smartbench-pro-rev-b.kicad_sch
$erc = $LASTEXITCODE
& $cli sch export netlist -o validation/native.net smartbench-pro-rev-b.kicad_sch
$net = $LASTEXITCODE
& $cli pcb drc --refill-zones --save-board --schematic-parity --all-track-errors --severity-all --exit-code-violations -o validation/native-drc.rpt smartbench-pro-rev-b.kicad_pcb
$drc = $LASTEXITCODE
Write-Host "Native ERC=$erc; netlist=$net; DRC=$drc. Reports are in validation."
if ($erc -ne 0 -or $net -ne 0 -or $drc -ne 0) { throw 'Release blocked: inspect and correct the native reports. Do not fabricate.' }
Write-Host 'Native rule checks passed. Manual electrical, footprint, assembly, procurement and safety review are still required.'
