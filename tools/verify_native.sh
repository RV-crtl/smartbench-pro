#!/bin/sh
cd "$(dirname "$0")/.." || exit 1
command -v kicad-cli >/dev/null || { echo 'KiCad 10 CLI not installed'; exit 1; }
kicad-cli version
kicad-cli sch erc --exit-code-violations --severity-all -o validation/native-erc.rpt smartbench-pro-rev-b.kicad_sch
E=$?
kicad-cli sch export netlist -o validation/native.net smartbench-pro-rev-b.kicad_sch
N=$?
kicad-cli pcb drc --refill-zones --save-board --schematic-parity --all-track-errors --severity-all --exit-code-violations -o validation/native-drc.rpt smartbench-pro-rev-b.kicad_pcb
D=$?
# Export review visuals even when the strict release gate fails.
# These are design-review artifacts, not fabrication approval.
kicad-cli pcb render --output validation/native-top.png --width 1800 --height 1200 --side top --background opaque smartbench-pro-rev-b.kicad_pcb || echo 'Top render unavailable'
kicad-cli pcb render --output validation/native-rear.png --width 1800 --height 1200 --side bottom --background opaque smartbench-pro-rev-b.kicad_pcb || echo 'Rear render unavailable'
kicad-cli sch export pdf -o validation/native-schematic.pdf smartbench-pro-rev-b.kicad_sch || echo 'Schematic PDF unavailable'
printf 'ERC=%s netlist=%s DRC=%s\n' "$E" "$N" "$D"
[ "$E" = 0 ] && [ "$N" = 0 ] && [ "$D" = 0 ] || exit 1
echo 'Native rule checks passed; manual engineering and procurement review still required.'
