# SmartBench Pro | Rev F — compact instrument layout

**5 V PCB bring-up and precision diagnostics · Engineering candidate · Fabrication HOLD**

![Front assembly preview](assembly-preview.png)

Rev F is a new 90 × 64 mm rounded, four-layer PCB implementation of the existing SmartBench design. All 136 footprints, 69 intended electrical nets and 406 connected terminals are preserved. The design provides protected DUT power, INA228 precision measurements, RP2350 transient acquisition, independent latch/watchdog protection and reference-load verification. Performance specifications remain design targets, not bench results.

## Open the design
Open `smartbench-pro-rev-b.kicad_pro` in KiCad 10. The legacy filename is retained for schematic and library compatibility. Native 3D view uses standard library models plus seven local approximate mechanical STEP models. Choose black mask and ENIG when specifying the manufacturing order; the actual finish is determined by the supplier.

Before fabrication, refill zones (B in the PCB editor) and run native ERC and DRC. Alternatively run `powershell -ExecutionPolicy Bypass -File .\tools\verify_native.ps1` or `sh tools/verify_native.sh`. Save and review the resulting reports. Do not order until the release checklist is completed.

## Rev E → F
| Metric | Rev E | Rev F |
|---|---:|---:|
| Bounding dimensions | 108 × 78.6 mm | 90 × 64 mm |
| Bounding area | 8,488.8 mm² | 5,760 mm² |
| Copper segments | 2,166 | 1,270 |
| Routed length | 3,117.01 mm | 2,779.21 mm |
| Vias | 292 | 309 |
| Defined copper zones | 5 | 31 |
| Footprints | 136 | 136 |
| Explicit connected pad nets | 69 | 69 |

- Replaced placement and routing; grouped protection, metrology, logic and hot-load bank; 4 mm-radius corners.
- Dedicated In1.Cu ground layer; ground zones on all four layers; local power zones and three independent 1.2 mm connector/load-bank power trunks. All zones require native fill. Explicit tracks provide connectivity without relying on zones.
- New black/white/ENIG styling, compact functional silkscreen, rear operating guide, mounting holes, accessible test pads, assembly map and local approximate STEP models. Some crowded probe labels are shown in the assembly map instead of on the front silk.
- No exposed solder busbars: the operating current is only 350 mA and adequately sized copper conductors are preferable. No intentional RF antenna; Pico 2 is the wired version.
- The electrical topology, BOM and off-board mechanical controls remain unchanged; no new all-part sourcing, circuit safety approval or firmware/bench validation has been performed.

## Evidence
`validation/routing_audit.json`: final independent geometry check of explicit tracks, vias and placement-derived pad polygons (not native KiCad DRC, does not evaluate filled zones). `validation/static_verification.txt`: executed static schematic and PCB mapping. `validation/power_path_estimates.csv`: approximate shortest resistive copper paths, not field-extracted resistance. `validation/wide_power_trunks.csv`: actual added conductors. `assembly-map.png`: footprint and test-pad identification. `docs/SENIOR_DESIGN_REVIEW.md`: decisions and outstanding checks. Earlier Rev E evidence is in `validation/history_rev_e` or named historical files. `tools/verify_geometry.py` repeats the independent snapshot audit (requires Shapely; pad geometry snapshot must be regenerated if placements or footprints change). `RELEASE_CHECKLIST.md`: mandatory fabrication hold gates.

## Repository
See `docs/GITHUB.md` for Git bundle upload instructions. Native CI is prepared but has not run. No remote repository has been created or modified.
