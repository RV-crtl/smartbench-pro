# Release status — Rev K

**Native CAD verification passed; fabrication HOLD.** [Native run 46200468140](https://github.com/RV-crtl/smartbench-pro/actions/runs/46200468140) reports 0 ERC violations, 0 DRC violations, 0 unconnected items and 0 schematic parity issues (KiCad 10.0.8). No clearance rules were weakened and no new exclusions were added.

The Pico library mismatch was resolved by separating 16 underside rule areas into explicit board-level keepouts, retaining two footprint-level USB rule areas and preserving the complete portable footprint in libraries/reference/. Geometry, pad definitions and restrictions were preserved. The active carrier footprint is project-specific; use the reference version in new carrier designs and keep the existing board rules aligned with U1.

Inherited DRC ignores: tuning-profile track geometries, footprint filters, footprint component type. Inherited ERC ignores: single-use global label, four-point junction, SPICE model and footprint filters. These are not new exceptions; they must be reviewed before fabrication. Zero violations describes the active configured checks, not universal correctness.

Firmware: [Rev K target build and host checks](https://github.com/RV-crtl/smartbench-pro/actions/runs/46183442303) passed. Actual electrical operation and thermal performance have not been tested. Follow the latest Actions run for current commit results.

Procurement, manufacturer land-pattern review, safety timing, physical fit, thermal analysis and prototype qualification remain outstanding. No Gerbers approved for manufacture. See RELEASE_CHECKLIST.md and docs/PROTOTYPE_ACCEPTANCE.md.

Publication: the author reports a public Circuit World snapshot. External-edit eligibility and actual competition Entry badge are unconfirmed. The GitHub project retains all source history; no claims of competition acceptance or certified performance are made.
