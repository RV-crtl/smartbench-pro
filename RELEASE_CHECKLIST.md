# Fabrication release hold — Rev E

Do not order until each of these has been checked using the actual KiCad project and supplier data.

- [ ] Open in KiCad 10 (the original project uses the 20260206 PCB format).
- [ ] Inspect all nine schematic sheets and confirm symbol/footprint matching against manufacturer land patterns; especially the Pico castellated pads, four-terminal shunt and exposed-pad packages.
- [ ] Run `tools/verify_native.ps1` (Windows) or `sh tools/verify_native.sh` (Linux). This fills and saves the copper zones, checks native ERC and schematic parity, and runs DRC. Resolve and rerun. The local geometric audit is NOT native DRC.
- [ ] Inspect actual routed board and zone after refill, including solder mask dams, silk-to-pad clearance, drill-to-copper, hole dimensions, return-current paths and component courtyards. Check connector access and USB port overhang.
- [ ] Review every power-path neck-down, via transition, and copper resistance. Verify 350 mA voltage-drop and thermal targets using actual copper stackup. Review short-circuit and fault timing using manufacturer data/models.
- [ ] Verify protection logic in all supply permutations and no automatic restart. Check external selector and ARM harness contacts, polarity and rating. Verify exact watchdog timing and powered-off behavior of all sensor inputs.
- [ ] Approve live supplier inventory, alternates, assembly compatibility and off-board controls. No stock reservation or live all-part approval was performed.
- [ ] Verify firmware integration, GPIO defaults, ADC settling, calibration and bench procedure before powering a first prototype. Prioritize dummy loads and current-limited bench supply.
- [ ] Only after engineering approval, run `tools/export_fabrication.ps1 -EngineeringReviewApproved` to produce Gerbers and drills, or plot manually in KiCad. Inspect each layer and drill file before upload.
- [ ] For competition publication, confirm eligibility of external KiCad modifications with HeyPCB. No native HeyPCB project or submission was modified in this turn.

## Process choices
Four-layer FR4, 108 × 78.6 mm, nominal 1.6 mm. In1.Cu reserved for GND and has an unfilled GND zone. Minimum nominal trace and spacing 0.15 mm, through vias 0.55 mm / 0.30 mm drill, nominal annular ring 0.125 mm; preferred main power routing 0.8 mm. The old 0.20 mm / 0.70 mm via constraints were replaced with these explicit process targets; verify actual supplier stackup and capabilities. Four-layer capability reference: https://jlcpcb.com/capabilities/pcb-capabilities/ ; CLI reference: https://docs.kicad.org/10.0/en/cli/cli.html . No native fabrication outputs included in this archive.

Rev E: review the relocated Pico keepouts, five unfilled copper zones, 16 ground-stitch vias, and the 0.25 mm via / 0.30 mm component-hole clearance rule. Confirm actual process, native zone fill, mask and DRC. See docs/SENIOR_DESIGN_REVIEW.md.
