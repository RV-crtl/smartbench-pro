# SmartBench Pro — engineering release control

**Fabrication HOLD — Rev J.** Full source and Rev D–J commit history imported into main. Engineering commit `5696e3d481cfd183fdd78272c3570067fe7b0b33` centres seven via junctions and removes duplicate segments. Local geometry and connectivity audits pass.

Native KiCad 10.0.8 Rev J review completed: **0 ERC errors/warnings, 0 DRC errors, 1 DRC warning, 0 unconnected pads, 0 schematic parity findings**. The warning is the Pico U1 footprint/library mismatch; it was not suppressed. DRC strict exit failed because of this warning. Actual refilled PCB and reports are in the artifact at https://github.com/RV-crtl/smartbench-pro/actions/runs/46181916224 . Inherited ignored checks are listed in the reports (DRC: tuning-profile geometries, symbol footprint filters and footprint component type; ERC: single-use global label, four-point junction, SPICE model and footprint filters).

Rev G native: 104 DRC findings, four unconnected items, 148 parity findings. Rev I enabled three additional manufacturing checks; Rev J resolves all 14 track/via centring warnings. Firmware built successfully with Pico SDK 2.2.0: https://github.com/RV-crtl/smartbench-pro/actions/runs/46181001352 . No physical hardware tests conducted.

Do not order boards yet. Required: investigate U1 mismatch and qualify actual component packages, supply and assembly, safety timing and power sequencing, filled planes, mechanical/harness fit; then use gated fabrication exporter and inspect outputs. Physical bring-up and calibration remain unperformed. Arbitrary-event circular capture, persistent calibration and full dashboard remain incomplete. Competition eligibility needs organiser confirmation of external KiCad edits; no HeyPCB submission made.
