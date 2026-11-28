# RP2350 firmware (Rev G candidate)

Build with Pico SDK 2.2 or later, `PICO_SDK_PATH` configured, and the supported ARM embedded toolchain:

```
cmake -S firmware -B build/firmware -DPICO_BOARD=pico2
cmake --build build/firmware -j
```

This is an uncompiled target implementation until the native SDK CI job succeeds. Do not flash into an energised DUT setup. First verify GPIO mapping and power-off behaviour with the DUT supply disconnected. GP20 is not fitted; USB ACK is used after physical ARM has been observed open and then closed. Acknowledgement expires after 5 s and is consumed once. No command can bypass the hardware latch. Any software fault or disarm invalidates the token. Use the interactive host tool so heartbeat commands are sent while the operator reads measurements; on host loss output should shut off within 1.5 s (verify on hardware).

Precision path: identity checks on all five I2C sensors; low shunt range, triggered INA228 measurements, nominal resistor conversion, TMP117 125 ms nominal continuous conversion. Readiness checked on INA228, but actual sampling timing, TMP117 freshness and bus fault injection require hardware testing. Both temperature sensors must be below 70 C before software enables. The firmware's 370 mA trip is an additional software limit, not a replacement for hardware current limiting. Energy integration uses the selected load voltage, with nominal uncalibrated measurements.

Fast path: 90,000 16-bit ADC FIFO entries over a target 300 ms, three sequential channels, DMA. CAP_ARM and CAP_LOAD are scheduled-event captures; approximately 50 ms pre-event and remaining post-event, actual event sample index reported. They are NOT arbitrary-event continuous pre-trigger acquisition. Faults during capture are flagged; sample timing and FIFO errors require bench qualification. Continuous circular trigger, calibrated metrology, nonvolatile calibration and validated fault classifiers remain future engineering tasks. Host metrics are nominal only. Device packets carry CRC32 and sample count. USB transfer only after disarm. No guaranteed simultaneous sampling or unrestricted streaming.
