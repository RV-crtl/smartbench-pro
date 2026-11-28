# Repository and engineering workflow

The default branch contains the current editable hardware, firmware, host and mechanical sources. History and archived snapshots preserve the prior development stages.

Use a feature branch and pull request for changes. CI runs source-integrity checks, native KiCad ERC/DRC with zone refill and schematic parity, host tests, C++ safety-policy tests and a Pico SDK target build. The native CAD artifact contains reports, netlist, refilled PCB and native render/PDF outputs when supported. The software artifact contains compiled UF2 and ELF files. Download them from the specific workflow run; artifacts expire after their retention period.

For PCB changes, preserve safety circuitry and keepouts; inspect the actual native reports. Never remove checks or relax design rules merely to obtain a passing status. The reference library contains the full portable Pico footprint, and the current board has sixteen board-level underside keepouts. The regression checker enforces their relative geometry.

Use the release checklist for manual engineering signoff. Manufacturing outputs are gated and are not published automatically. Commit sources and reproducible tests, not temporary files or supplier credentials. Keep historical evidence separate from current release claims. No force-push is required.
