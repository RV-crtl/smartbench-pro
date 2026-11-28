param([switch]$EngineeringReviewApproved)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
if (!$EngineeringReviewApproved) { throw 'No fabrication export. Complete the review in RELEASE_CHECKLIST.md before explicitly approving.' }
& "$PSScriptRoot\verify_native.ps1"
$cmd = Get-Command kicad-cli -ErrorAction SilentlyContinue
$cli = if ($cmd) { $cmd.Source } else { "$env:ProgramFiles\KiCad\10.0\bin\kicad-cli.exe" }
if (Test-Path fabrication_review_required) { throw 'Existing output folder: archive/remove it before export.' }
New-Item -ItemType Directory fabrication_review_required | Out-Null
& $cli pcb export gerbers --check-zones --layers 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts' -o 'fabrication_review_required/' smartbench-pro-rev-b.kicad_pcb
if ($LASTEXITCODE -ne 0) { throw 'Gerber export failed.' }
& $cli pcb export drill -o 'fabrication_review_required/' smartbench-pro-rev-b.kicad_pcb
if ($LASTEXITCODE -ne 0) { throw 'Drill export failed.' }
Write-Host 'Exported files require final Gerber viewer inspection before order.'
