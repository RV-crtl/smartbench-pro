# SmartBench Pro

**Self-verifying PCB bring-up and precision diagnostics | Rev K**

[![Engineering verification](https://github.com/RV-crtl/smartbench-pro/actions/workflows/release-review.yml/badge.svg?branch=main)](https://github.com/RV-crtl/smartbench-pro/actions/workflows/release-review.yml)

SmartBench Pro combines protected 5 V PCB power-up, precision current and voltage metrology, fast transient acquisition and four-state reference-load verification in a compact four-layer instrument. It is an engineering design candidate, not a qualified commercial instrument.

**Native CAD: zero reported ERC/DRC violations, unconnected items and parity findings in [run 46200468140](https://github.com/RV-crtl/smartbench-pro/actions/runs/46200468140). Fabrication remains on hold pending manual and physical qualification.**

![CAD-derived front assembly preview](assembly-preview.png)

*Assembly illustration from the compact Rev F layout; use the current native CI render for actual artwork and revision markings.*

## Architecture

| Subsystem | Design |
|---|---|
| Protected power path | 5 V nominal / 350 mA continuous DUT target; current-limited latch-off switch and four-terminal shunt |
| Independent supervision | Physical ARM and mode selector, voltage-window monitor, hardware latch and external watchdog |
| Precision acquisition | Three INA228 monitors; selected-load voltage and shunt current |
| Fast acquisition | Three sequential RP2350 ADC channels; target 100 kS/s/channel, approximately 10 kHz analogue bandwidth |
| Self-verification | 100 Ω and 22 Ω switched reference loads, four load combinations |
| Thermal monitoring | Two sensors near the precision and reference-load regions |
| Controller | Raspberry Pi Pico 2, independently USB powered; shared ground, no isolation |
| Mechanical | 90 × 64 mm four-layer board and open bench base |

The acquisition rates and measurement accuracy are design targets, not measured performance. The firmware supports scheduled-event capture, not qualified arbitrary-event pre-trigger capture. Persistent calibration, full dashboard and validated fault classifiers remain development work.

## Quick start

1. Clone or download this repository.
2. Open `smartbench-pro-rev-b.kicad_pro` in KiCad 10.0.8 (the legacy filename is intentional). Use the included local libraries.
3. Inspect the nine functional schematic sheets and four-layer PCB. Refill copper zones before reviewing the board.
4. Run `sh tools/verify_native.sh` on Linux, or `powershell -ExecutionPolicy Bypass -File tools/verify_native.ps1` on Windows.
5. Review the latest [CI artifacts](https://github.com/RV-crtl/smartbench-pro/actions) and [release checklist](RELEASE_CHECKLIST.md). Do not order or energise a prototype without appropriate engineering review.

### Firmware and host

Build with Pico SDK 2.2.0 (including submodules) and the ARM embedded toolchain:

```sh
cmake -S firmware -B build/firmware -DPICO_BOARD=pico2
cmake --build build/firmware -j2
python -m unittest discover -s host -v
```

See [firmware](firmware/README.md) and [host tools](host/README.md) for SDK setup, USB commands and operational limitations. The compiled UF2 and ELF are CI artifacts, not proof of hardware operation.

## Project map

| Resource | Location |
|---|---|
| PCB, root schematic and project | Root KiCad files |
| Functional schematics | [sheets/](sheets/) |
| Local component libraries | [libraries/](libraries/) |
| Embedded software and tests | [firmware/](firmware/) |
| USB host tools | [host/](host/) |
| Mechanical CAD | [mechanical/](mechanical/) |
| Procurement BOM | [BOM](BOM.csv), [consolidated BOM](BOM_order_consolidated.csv), [external controls](BOM_offboard.csv) |
| Engineering checks | [tools/](tools/), [validation/](validation/) |
| Release gates | [REPOSITORY_STATUS.md](REPOSITORY_STATUS.md), [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) |
| Prototype acceptance | [Test plan](docs/PROTOTYPE_ACCEPTANCE.md) |
| Competition description | [submission/ENTRY.md](submission/ENTRY.md) |
| Historical source snapshots | [archive/](archive/) and Git history |

## Verification and contribution

Every pull request and main-branch update is checked by GitHub Actions. The pipeline checks schematic terminal mapping, the ideal Boolean safety model, all 18 Pico keepout regions, native ERC, zone-refilled DRC, schematic parity, host tests, re-arm policy tests and the target firmware build. Native reports, rendered board views and compiled firmware are downloadable from the run. The original portable Pico footprint is in `libraries/reference/`; the current carrier uses 16 board-level underside keepouts and two footprint-level USB rule areas. Do not move U1 without preserving these rules.

The engineering verification pipeline does not certify manufacturer footprint suitability, electrical timing, calibration, procurement, mechanical fit or physical safety. Review the inherited ignored rules in the actual reports. No fabrication release is approved.

## Development and provenance

SmartBench began in HeyPCB and was developed further in KiCad with AI-assisted engineering. Rev A–C established the concept and circuit; Rev D–F introduced routing, planes and compact placement; Rev G added firmware and mechanical CAD; Rev H–J resolved native CAD findings; Rev K finalised artwork and Pico keepout consistency. The author reports publishing the design to Circuit World. Competition eligibility and Entry badge have not been independently confirmed. Verify licensing and third-party library rights before reuse; the author selected CERN-OHL-S v2 on the publication, but repository-wide licensing has not been established.
