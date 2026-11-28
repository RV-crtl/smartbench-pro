# Rev K — release checklist

**Fabrication HOLD.** Native rule-check success is necessary but not sufficient for fabrication release.

## Completed engineering checks

- [x] Editable KiCad project, local symbols and footprints, nine schematic sheets and routed four-layer board.
- [x] Native KiCad 10.0.8 ERC and zone-refilled DRC: zero reported violations, zero unconnected items and parity issues in run 46200468140.
- [x] Pico footprint parity repair retains all 18 rule areas; exact alignment regression check added.
- [x] Reference Pico 2 firmware build and offline tests passed in run 46183442303.
- [x] Mechanical base CAD and preliminary mounting review generated.
- [x] GitHub revision history and design provenance preserved.
- [x] Author reports publication of a Circuit World snapshot.

## Before fabrication

- [ ] Review the latest CI run and actual filled copper, all native reports and inherited ignored rules.
- [ ] Independently check package-specific pad mapping, land patterns, paste, mask, assembly and courtyard geometry for every fitted component.
- [ ] Confirm supplier stock, pricing, lifecycle, actual MPNs, approved alternatives and selector/ARM harness contact ratings.
- [ ] Check manufacturer stackup, copper resistance, thermal derating, fuse coordination, protection latch/watchdog timing, brownout, power-off backfeed and mode-switch sequencing.
- [ ] Check the full mechanical assembly, connector access, mounting and underside clearances against actual parts.
- [ ] Document and approve the engineering review. Use the gated exporter; inspect Gerbers, drill, PnP, STEP and assembly outputs before ordering.
- [ ] Conduct controlled dummy-load bring-up, measure all safety responses, calibrate and validate acquisition accuracy, bandwidth and heat limits before connecting a valuable DUT.

## Competition

- [ ] Verify the published snapshot matches the intended design.
- [ ] Confirm eligibility of externally refined design with organiser, and the competition Entry badge.
- [ ] Verify licence and third-party library rights.

Process target: 90 × 64 mm, four-layer FR4, 1.6 mm nominal thickness, 0.15 mm nominal minimum copper width/clearance, 0.60/0.30 mm vias, 0.50 mm copper-edge gap, 0.25 mm via-hole and 0.30 mm component-hole copper clearance. Black mask, white legend, preferred ENIG. Confirm all specifications with the selected fabricator. Do not interpret a checklist or native rule pass as hardware safety certification.
