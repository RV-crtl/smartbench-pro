# SmartBench Pro | Rev E

**Precision PCB bring-up and diagnostics — routed engineering candidate. Fabrication HOLD.**

SmartBench combines protected 5 V / 350 mA DUT power, precision INA228 metrology, a fast three-channel RP2350 acquisition path, independent hardware supervision and two self-test loads. Performance targets are not physical test results.

![Assembly geometry preview](assembly-preview.png)

## Open and review

Open `smartbench-pro-rev-b.kicad_pro` in KiCad 10. The legacy filename preserves project compatibility. Local libraries and nine functional schematic sheets are included. Four sheets now use A4, five use A3. Refill zones and run native checks using `tools/verify_native.ps1` (Windows) or `sh tools/verify_native.sh` (Linux). Inspect the generated reports and resolve any findings. Do not order or power the board yet.

## Rev E improvements

- Trimmed the 110 × 80 mm board envelope to 108 × 78.6 mm (3.54% area reduction); retains the largely unchanged Rev D component placement and thermal separation.
- Corrected 18 relocated non-wireless Pico 2 footprint keepouts in the PCB and project library; removed five Pico W-specific rule areas, detoured the affected I2C connection. No intentional RF antenna on this wired instrument.
- Four ground zones (one per copper layer) and a local 3.3 V inner-layer power zone; 16 additional ground stitching vias. **Zones remain unfilled** until native KiCad execution. In1.Cu has only ground tracks.
- 2,166 copper segments (down from 2,226), 292 vias (up from 276), 3,117.01 mm routed length (down from 3,139.91 mm); 11 additional power sections widened.
- Reflowed schematic functional blocks; all 406 intended terminal mappings preserved. Repositioned 79 visible references and relocated 38 crowded references to fabrication layer. Added revised functional and safety markings.
- Local explicit-copper audit: all 69 intended nets connected, zero modeled cross-net contacts, zero modeled copper gaps below 0.15 mm. This does not include native filled zones or every manufacturing check.
- 133 existing via-to-foreign-copper cases below the previous 0.30 mm target (minimum 0.2829 mm). Adopted 0.25 mm via target; retained separate 0.30 mm component-hole target. Native rule resolution and supplier approval required.

## Repository and verification

`.github/workflows/kicad-review.yml` is prepared to run the official KiCad container on future GitHub pushes; CI has not been executed here. See `docs/GITHUB.md` for publishing the separate two-commit Git bundle. No remote repository has been created or modified.

## Evidence

- `docs/SENIOR_DESIGN_REVIEW.md`: ranked findings, calculations and remaining release gates.
- `validation/routing_audit.json`, `validation/*clearance.csv`, `validation/hole_to_copper.csv`, `validation/module_keepout_findings.csv`: independent geometric evidence.
- `validation/static_verification.txt`: executed schematic/PCB mapping checks.
- `validation/schematic_layout_metrics.csv`: schematic reflow metrics.
- `assembly-preview.png`, `copper-preview.png`, `previews/`: custom previews derived from actual CAD geometry, not native 3D or native schematic exports.
- `BOM*.csv`: procurement candidates, not live stock approval.
- `RELEASE_CHECKLIST.md`: fabrication release requirements. No Gerbers supplied.

The electrical topology is unchanged. Selective datasheet review and abstract logic checks do not validate physical safety. All-part sourcing, native ERC/DRC, solder mask, courtyards, zone fill, assembly, timing, thermal and bench validation are outstanding. External edits may affect HeyPCB competition eligibility.
