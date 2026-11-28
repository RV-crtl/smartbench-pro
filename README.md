# Rev J — fabrication hold

Rev J centers seven via junctions flagged in Rev I, removes six duplicate/zero-length segments, and preserves the previous clearance constraints. Rev I native ERC: 0; DRC: 15 warnings (14 via centering, one Pico library mismatch), 0 errors, 0 unconnected, 0 parity findings. Rev J native recheck required. No physical or procurement qualification.

# Rev H: native-check corrective candidate

**Fabrication HOLD.** See [Rev H corrections](docs/REV_H_CORRECTIONS.md). Rev G native ERC passed, DRC did not. Target firmware compilation passed on GitHub. Rev H recheck required.

# SmartBench Pro | Rev G

**Protected 5 V PCB bring-up · precision and transient diagnostics**

Engineering candidate — **FABRICATION HOLD**. Rev G retains the compact 90 × 64 mm four-layer Rev F board and its protected load path, three precision INA228 monitors, fast analogue acquisition, RP2350, independent watchdog/latch and four-state reference-load design. Back silk is now minimal; the restored firmware is revised to match the actual GPIO and sensor configuration; an open mechanical base and automated verification/exports are included. No native or hardware performance claims are made.

![Front layout from Rev F baseline, same physical layout in Rev G](assembly-preview.png)

![Rev G rear silkscreen, simplified CAD-derived preview](rear-preview.png)

## Start here

Open `smartbench-pro-rev-b.kicad_pro` in KiCad 10.0.8. The legacy filename is retained. Press B to refill zones, and execute native ERC and DRC with schematic parity using `tools/verify_native.ps1` or `tools/verify_native.sh`. GitHub Actions runs the native CAD and firmware checks and retains actual results. The local execution environment had no KiCad CLI or Pico SDK; both native attempts were blocked. Never order before the release gates pass.

| Metric | Rev G |
|---|---:|
| Bounding size | 90 × 64 mm |
| Layers | 4 |
| Footprints | 136 |
| Explicit connected nets | 69 |
| Schematic/PCB mapped terminals | 406 |
| Track segments / total length | 1,270 / 2,779.21 mm |
| Vias | 309 |
| Defined copper zones | 31 (native refill required) |

Conservative route shortening found no acceptable candidates with the current geometric constraints; no further compaction was forced. The previous front preview is a simplified Rev F geometry representation with the old revision label; physical placement and copper are unchanged, the actual front silk says Rev G. Native renders are not yet generated.

## Files
- KiCad project, nine functional sheets, local symbols, footprints and approximate STEP models.
- `firmware/`: Pico SDK C++ reference firmware, pure C++ re-arm policy tests, `host/`: interactive USB CLI, waveform CSV/JSON, reference-load screening and offline unit tests.
- `mechanical/`: valid open support base STEP/STL, source, mounting geometry check.
- `validation/`: actual static connectivity checks, copper-geometry audit, host tests, native/SDK attempt logs, rear legend checks and historical results.
- `BOM.csv`, `BOM_order_consolidated.csv`, `BOM_offboard.csv`: candidate parts, not guaranteed stock.
- `archive/`: exact Rev A, B.1, C and original Inky source snapshots; Rev D–G in Git history.
- `docs/RELEASE_GATE.md`, `RELEASE_CHECKLIST.md`: outstanding review and fabrication blockers.
- `tools/export_fabrication.*`: gated fabrication, assembly and mechanical export scripts. No Gerbers included until actual validation passes.

## Development history
Rev A concept; Rev B.1 engineering candidate; Rev C schematic; Rev D routed baseline; Rev E plane/keepout improvement; Rev F compact board; Rev G firmware/mechanical/rear artwork and release-control work. Earlier geometry checks are independent approximations; not evidence of native DRC. No licence is selected by this package; confirm original design rights, library attribution and competition eligibility before treating the public Git repository as an open-hardware release.
