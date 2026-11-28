param([switch]$EngineeringReviewApproved)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (!$EngineeringReviewApproved) { throw 'Fabrication HOLD. Complete RELEASE_CHECKLIST.md and explicitly approve.' }
& "$PSScriptRoot\verify_native.ps1"
$cmd = Get-Command kicad-cli -ErrorAction SilentlyContinue
$cli = if ($cmd) { $cmd.Source } else { "$env:ProgramFiles\KiCad\10.0\bin\kicad-cli.exe" }
function Run-KiCad { & $cli @args; if ($LASTEXITCODE -ne 0) { throw "KiCad export failed: $args" } }
$out = 'fabrication_review_required'
if (Test-Path $out) { throw 'Archive/remove previous fabrication outputs first.' }
New-Item -ItemType Directory "$out/gerbers", "$out/assembly" | Out-Null
$b = 'smartbench-pro-rev-b.kicad_pcb'; $s = 'smartbench-pro-rev-b.kicad_sch'
Run-KiCad pcb export gerbers --check-zones --layers 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts' -o "$out/gerbers/" $b
Run-KiCad pcb export drill --format excellon --excellon-separate-th -o "$out/gerbers/" $b
Run-KiCad pcb export pos --format csv --units mm --side front --smd-only --exclude-dnp -o "$out/assembly/front-placement.csv" $b
Run-KiCad pcb export pos --format csv --units mm --side back --smd-only --exclude-dnp -o "$out/assembly/back-placement.csv" $b
Run-KiCad sch export pdf -o "$out/assembly/schematic.pdf" $s
Run-KiCad pcb export pdf --layers 'F.Fab,B.Fab,Edge.Cuts' --mode-multipage -o "$out/assembly/" $b
Run-KiCad pcb export step -o "$out/assembly/board.step" $b
Run-KiCad pcb export ipcd356 -o "$out/assembly/board.d356" $b
Copy-Item BOM.csv,BOM_order_consolidated.csv,BOM_offboard.csv,validation/native-erc.rpt,validation/native-drc.rpt,validation/native.net,mechanical/smartbench_open_base.step,mechanical/smartbench_open_base.stl "$out/assembly/"
Get-ChildItem $out -Recurse -File | Get-FileHash -Algorithm SHA256 | Export-Csv "$out/SHA256SUMS.csv" -NoTypeInformation
Write-Host 'Candidate manufacturing outputs generated. Review Gerber viewer, PnP, stackup, mask, drill, procurement and assembly before ordering.'
