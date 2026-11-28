# Preliminary analytical checks — Rev C-SCH
All results are nominal or simple worst-case calculations; not SPICE or bench data.

| Quantity | Calculation | Result |
|---|---|---:|
| Nominal current limit | 23950 / 60.4^0.977 (mA) | 435.75 mA |
| Shunt at 350 mA | 0.35 × 0.025 | 8.75 mV |
| Shunt dissipation | 0.35² × 0.025 | 3.06 mW |
| Ideal INA228 low-range current step | 78.125 nV / 25 mΩ | 3.125 µA |
| 1 µV offset equivalent | 1 µV / 25 mΩ | 40 µA |
| UV rising threshold nominal | 0.4 × (1 + 102/10) | 4.48 V |
| OV rising threshold nominal | 0.4 × (1 + 127/10) | 5.48 V |
| Watchdog | CWD 10k to VDD, SET1 high | 170–230 ms |
| 100 Ω max ideal load | 5.1 / 99 | 51.52 mA |
| 22 Ω max ideal load | 5.1 / 21.78 | 234.16 mA |
| Both loads max ideal | sum above | 285.67 mA |
| 100 Ω max power | 5.1² / 99 | 0.263 W |
| 22 Ω max power | 5.1² / 21.78 | 1.194 W |
| Nominal filter pole | 1 / (2π × 1k × 10nF) | 15.92 kHz |
| Cascade identical RC poles | fp × sqrt(sqrt(2)−1) | 10.24 kHz |
| Fast current voltage at 350 mA | 0.5 + 100 × 0.025 × 0.35 | 1.375 V |
| 300 ms fast capture memory | 3 × 100000 × 0.3 × 2 | 180 kB |
| Strong default pull-down | 120 µA assumed leakage × 1k | 0.12 V (illustrative) |

Reference loads have 3 W nameplate ratings each; actual thermal derating and temperature must be established. The total above neglects voltage loss but also excludes discharge/divider currents (sub-mA at nominal voltage). Current-limit tolerance and transient peaks must be checked against the latest TPS2553-1 datasheet; earlier estimated range 387–491 mA is not a measured result. The analogue filter calculation assumes ideal source and buffer, nominal capacitance, and neglects ADC sample/hold loading and switch parasitics. At 50 kHz two ideal 15.9 kHz poles attenuate by only about 21 dB, so alias rejection remains a bench-verification requirement. Precision uncertainty also includes shunt tolerance (0.5%), temperature, calibration, voltage channel mismatch and timing. Do not equate ADC counts with usable resolution.
