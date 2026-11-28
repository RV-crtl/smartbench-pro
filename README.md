# SmartBench Pro — Rev D

**Fully connected routed engineering candidate. Fabrication release remains on HOLD pending native verification and engineering approval.**

This release rebuilds the Rev C schematic presentation and performs actual copper routing on the four-layer KiCad PCB. It uses the latest Inky-derived Rev C connectivity model, 136 footprints, 69 nets and 406 mapped electrical terminals. The board is expanded to 110 × 80 mm with four corner mounts, accessible edge connections, organised power/safety, precision/fast acquisition and reference-load regions. It retains the 5 V/350 mA architecture, Pico 2, INA228 precision monitors, fast ADC path, watchdog, voltage supervision and reference loads.

## Open in KiCad

Open `smartbench-pro-rev-b.kicad_pro` using KiCad 10 (free). The name is retained for project and hierarchical symbol-instance compatibility. Open the schematic hierarchy; the nine redesigned functional pages are A3. Open the PCB editor to view the actual copper. Press B to fill zones, or run `tools/verify_native.ps1` to refill and save automatically while running native ERC/DRC. **Do not send to a PCB manufacturer yet.**

## Actual changes
- Reconstructed functional schematic blocks and 54 direct local connections; inserted 126 conventional power symbols. Preserved all intended pin nets; no new circuitry or firmware claims.
- Repositioned all footprints; co-located decouplers/passives with active devices and moved power reference loads into a separate hot region. Corner holes and chamfered board outline.
- Routed 2,226 copper segments and 276 plated vias. Wider paths implemented where geometry permits, including 588 widened segment sections. In1.Cu dedicated ground zone is defined but unfilled; explicit ground tracks preserve graph connectivity without depending on its fill.
- Independent geometry audit: all 69 intended nets physically connected in the modeled pads/tracks/vias; no modeled cross-net contact, no modeled gap below 0.15 mm, no checked drill-pair gap below 0.30 mm, no modeled copper-edge gap below 0.50 mm. This is NOT a KiCad DRC result.
- All 406 intended schematic terminal-to-net mappings and all 406 PCB pad-to-net mappings checked. Independent Boolean interlock model passes 4,096 cases; this is not timing simulation or physical safety evidence.

## Key files

`smartbench-pro-rev-b.kicad_sch`, `sheets/`, `smartbench-pro-rev-b.kicad_pcb`, `libraries/`: editable KiCad design.
`copper-preview.png`, `previews/`: custom geometric renderings of the actual project (not native KiCad exports or 3D visuals).
`validation/routing_audit.json`, `validation/copper_open_nets.json`, `validation/*clearance.csv`: local audit data.
`validation/static_verification.txt`: executed schematic connectivity check.
`BOM.csv`, `BOM_order_consolidated.csv`, `BOM_offboard.csv`: existing procurement candidates, not approved live stock.
`tools/verify_native.ps1`, `tools/verify_native.sh`: native release-check workflows, not executed here.
`RELEASE_CHECKLIST.md`: required release actions; fabrication export guarded by explicit engineering approval.

## Limitations

No native KiCad installation was available in the execution environment; installation attempts could not reach package repositories. No native ERC, DRC, zone fill, visual 3D model, solder-mask, or native assembly report was generated. Physical test results and all-part sourcing are pending. Prior electrical review risks remain in `validation/engineering_review.md` (retained historical Rev C review). The circuit topology is unchanged in Rev D, so static wiring improvements do not independently validate the circuit's safety. Local geometry audit models custom pad polygons and circular via geometry, but is not an authoritative manufacturing engine. No Gerbers are supplied. Review all design warnings, mechanical and thermal details, power-path bottlenecks, power-off and fault behavior. Never power an unreviewed board. External HeyPCB edits may affect competition eligibility.
