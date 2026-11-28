#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
[ "${1:-}" = '--engineering-review-approved' ] || { echo 'Fabrication HOLD. Complete RELEASE_CHECKLIST.md and explicitly approve.' >&2; exit 1; }
sh tools/verify_native.sh
OUT=fabrication_review_required
[ ! -e "$OUT" ] || { echo 'Archive/remove previous fabrication outputs first.' >&2; exit 1; }
mkdir -p "$OUT/gerbers" "$OUT/assembly"
B=smartbench-pro-rev-b.kicad_pcb
S=smartbench-pro-rev-b.kicad_sch
kicad-cli pcb export gerbers --check-zones --layers 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts' -o "$OUT/gerbers/" "$B"
kicad-cli pcb export drill --format excellon --excellon-separate-th -o "$OUT/gerbers/" "$B"
kicad-cli pcb export pos --format csv --units mm --side front --smd-only --exclude-dnp -o "$OUT/assembly/front-placement.csv" "$B"
kicad-cli pcb export pos --format csv --units mm --side back --smd-only --exclude-dnp -o "$OUT/assembly/back-placement.csv" "$B"
kicad-cli sch export pdf -o "$OUT/assembly/schematic.pdf" "$S"
kicad-cli pcb export pdf --layers 'F.Fab,B.Fab,Edge.Cuts' --mode-multipage -o "$OUT/assembly/" "$B"
kicad-cli pcb export step -o "$OUT/assembly/board.step" "$B"
kicad-cli pcb export ipcd356 -o "$OUT/assembly/board.d356" "$B"
cp BOM.csv BOM_order_consolidated.csv BOM_offboard.csv "$OUT/assembly/"
cp validation/native-erc.rpt validation/native-drc.rpt validation/native.net "$OUT/assembly/"
cp mechanical/smartbench_open_base.step mechanical/smartbench_open_base.stl "$OUT/assembly/"
(cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
echo 'Exported candidate manufacturing outputs. Inspect Gerber viewer, stackup, solder mask, drill, PnP rotations, procurement and assembly before ordering.'
