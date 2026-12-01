# Prototype acceptance plan — pending physical work
Do not energise a board until all manual release gates are signed off. Test only with current-limited regulated 5 V, dummy loads and no valuable DUT.
Record the exact PCB revision, calibrated instruments, source limit, environmental temperature and exact fitted part numbers. Verify every manufacturer land pattern, BOM discrepancy, harness and Pico keepout first.
1. With DUT supply absent, inspect continuity and absence of shorts, then verify no backfeed under USB-only and DUT-only supply sequences. Verify ARM open, mode invalid/OFF and watchdog faults keep output disabled.
2. With a sacrificial dummy load and external limiting, record latch-off, brownout, host disconnect, reset and physical disarm timing. Verify restoration alone does not enable output; require fresh physical sequence and acknowledgement.
3. Measure each reference resistor and reference voltage independently. Compare four measured load states with traceable bench instruments; record 30 repeated cycles, offsets, gain and temperature drift. Do not equate the host screening threshold with calibrated accuracy. Qualification limits must be defined before measurement and justified by verified tolerances.
4. Test load-step acquisition using oscilloscope comparison, sample timing, channel skew, ADC saturation and alias rejection. Verify CRC and disarm before transfer.
5. Check load resistor temperature and derating, continuous and duty-cycled loads, supply path voltage drops, fuse/switch behavior and open fixture clearances. Define safe maximum duty cycle and record worst-case temperature.
6. Store raw measurements and uncertainty budget. Reassess every gate in RELEASE_CHECKLIST.md before any fabrication/energisation decision.
No results are asserted; this is the test plan, not a completed report.
