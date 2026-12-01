# SmartBench Pro — Self-Verifying PCB Bring-Up and Precision Diagnostics Workstation

## Why this project exists
The first energisation of a newly assembled PCB is a difficult diagnostic task. A conventional supply and multimeter can show current and voltage, but a measurement chain that has not been checked can itself mislead the operator. SmartBench Pro integrates a deliberately armed, low-voltage DUT power path, precision monitoring, scheduled-event waveform capture and internal reference loads into one bench instrument.

## Design contribution
The 90 × 64 mm, four-layer carrier integrates three INA228 digital measurement channels, a separate analogue transient path, two temperature sensors, a USB-powered Raspberry Pi Pico 2, a hardware current-limiting switch, external watchdog and latch, and manual ARM and DUT/OFF/TEST selection. Two switched nominal 100 Ω and 22 Ω loads create four test states. The reference sequence can screen for gross discrepancies in the nominal current reading before the operator connects an external DUT. It is a diagnostic self-check, not traceable calibration.

## Architecture and intended operation
1. Power the Pico 2 from USB and supply the DUT path from a regulated 5 V source (350 mA continuous design target).
2. With the hardware ARM open, select OFF or TEST and check status. The hardware and software both inhibit unattended re-arming.
3. After qualification of the assembled hardware, use TEST and the explicit arming sequence, then exercise the four reference states. The host utility records nominal current, voltage, residuals and temperature in JSON.
4. Once disarmed, inspect the results. DUT mode is intended for controlled low-energy PCB bring-up. Scheduled load transitions may be captured using three sequential ADC channels and DMA. The design target is 100 kS/s per channel over 300 ms; this is not simultaneous sampling or measured bandwidth.
5. The host utility exports capture CSV and nominal summary JSON. Physical measurement accuracy, arbitrary-event trigger capture and persistent calibration are not established.

## Quantitative engineering evidence
The reference-load model includes the nominal 10 kΩ bleed and 40 kΩ divider used by the host utility. At an ideal 5 V node, the four states draw approximately 0.625, 50.625, 227.898 and 277.898 mA. At 4.9–5.1 V with hypothetical ±1% and ±5% resistor tolerances, the supplied reproducible model calculates conditional current and resistor power envelopes and compares resistor-only residuals against the current host screening rule (±3% of nominal current + 1 mA). This is a sensitivity calculation, not measured data. The exact resistor tolerance must be checked against the selected ordering codes; the ±5% scenario exposes the risk of false rejection under the present screening rule. It ignores sensor error, switch resistance, temperature and timing. A 25 mΩ shunt develops a nominal 8.75 mV at 350 mA. At 5.1 V and −5% reference resistance, both switched resistors together dissipate approximately 1.52 W; thermal qualification remains necessary.

## Engineering verification
The attached native KiCad reports, static terminal and keepout checks, and host/firmware policy tests document the configured design checks. The original Rev K target firmware was compiled using Pico SDK 2.2.0. See the repository and attached provenance for exact runs. The source contains existing rule exclusions, documented in REPOSITORY_STATUS.md. The design began in HeyPCB, was refined in KiCad, and the PCBWay edition adds reproducible quantitative analysis and documentation. No new electrical topology or physical prototype is claimed for this edition.

## Files and reproducibility
Editable KiCad sources, local libraries, BOM (supplier availability unverified), firmware and host code, mechanical STEP/STL, native schematic PDF, actual PCB renders, analytical reference model/CSV and verification reports are supplied. Open smartbench-pro-rev-b.kicad_pro in KiCad 10.0.8. Use the original hardware and firmware interfaces described in the repository. Source: https://github.com/RV-crtl/smartbench-pro

## Status and safety
This is an engineering design entry, not a qualified commercial instrument. Fabrication HOLD remains in force: manufacturer land patterns, sourcing, stackup, assembly, protection timing, thermal limits, power-off backfeed, reference tolerance, calibration and physical bring-up remain outstanding. No Gerbers are supplied for ordering. Only low-energy isolated circuits and a regulated 5 V source are in scope; no mains, no CAT rating, no galvanic isolation. The design uses an open mechanical fixture, not a safety enclosure. Do not fabricate or energise until the release checklist is completed. Design and documentation developed with AI assistance. Confirm repository-wide and third-party licence rights before granting a reuse licence.
