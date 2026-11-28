# Fabrication release hold — Rev F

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
Four-layer nominal 1.6 mm FR4, 90 × 64 mm, 4 mm radius corners. Nominal 0.15 mm width and clearance, 0.60/0.30 mm through vias, 0.50 mm copper-edge gap, 0.25 mm via-hole and 0.30 mm component-hole copper spacing targets. Black mask, white legend, ENIG preferred; confirm zero mask expansion and 0.13 mm mask web with chosen fabricator. Native fill of 31 defined zones and DRC are pending. Verify local approximate STEP models, mounting clearance, 1.2 mm power trunks, thermal reliefs, reference-load heat and all silkscreen warnings. No fabrication outputs included.

## Rev G supplemental gates
- [ ] Actual native ERC/DRC reports and filled-zone inspection completed and every genuine issue fixed.
- [ ] Firmware compiled for Pico 2 with actual SDK; test GPIOs with DUT supply absent; verify fault timeout and physical rearm.
- [ ] Four-state self-test, calibration, timing, temperature and fault acceptance tests completed.
- [ ] Open bench base physically fitted and hot-load temperature/insulation/fastener clearances confirmed.
- [ ] Verify current availability and precise footprints of all parts and selector harness; no unresolved stock or lifecycle exceptions.
- [ ] Final generated Gerber/Excellon/PnP/STEP checked in actual viewers; no unsupported assumption of native verification.
- [ ] Competition organiser confirms external-edit workflow; user approves licence and publication.
