# SmartBench Pro — Self-Verifying PCB Bring-Up & Diagnostics

SmartBench Pro is a compact four-layer instrument designed to help engineers investigate the first power-up of an embedded PCB. Its protected 5 V / 350 mA DUT path combines hardware current limiting, independent watchdog and latch supervision, and deliberate physical arming. Three INA228 precision monitors are paired with a separate three-channel transient acquisition path. Two switched reference resistors enable four-state measurement-chain self-checking and load-step tests before attaching an external board. A USB-powered Pico 2 controller, reference firmware and host tools support structured diagnostic measurements and CSV/JSON export.

The engineering contribution is the integration of protection, dual-path metrology, reference-load verification and repeatable test sequencing on a 90 × 64 mm PCB, with a separate mechanical bench base. No claim of traceable calibration, hardware-measured performance or unique component-level fault identification is made.

## Evidence and provenance
The design began in HeyPCB and underwent iterative external KiCad engineering; the complete history is at https://github.com/RV-crtl/smartbench-pro. Native KiCad 10.0.8 [verification](https://github.com/RV-crtl/smartbench-pro/actions/runs/46200468140) reported zero ERC and DRC violations, zero unconnected items and zero schematic parity findings. Reference Pico SDK firmware compiled successfully. Existing ignored rules are documented in [repository status](../REPOSITORY_STATUS.md). Physical testing, full sourcing approval and final mechanical/thermal review are outstanding. Fabrication HOLD.

## Listing fields
- Title: SmartBench Pro — Self-Verifying PCB Bring-Up & Diagnostics
- Tags: test-equipment, instrumentation, pcb-bring-up, power-monitoring, embedded, diagnostics, precision-analogue, open-hardware
- Licence: author selected CERN-OHL-S v2 for the Circuit World listing; repository-wide licence and third-party component-library rights require confirmation.
- Author: use actual account name or chosen credit; disclose tool assistance.
- Publication: author reports a public snapshot; eligibility and competition Entry badge remain unverified.

Deadline: 30 Nov 2026 23:59 PT / 1 Dec 2026 18:59 AEDT. Official rules: https://heypcb.ai/challenge .
