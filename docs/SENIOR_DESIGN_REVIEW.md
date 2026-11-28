# Senior engineering review — Rev E

## Release decision: HOLD

The routed design has improved, but not enough evidence exists to certify fabrication. A new PCB revision should not be declared ready based on cosmetic appearance or a routing graph alone.

| Priority | Finding / decision | Evidence / next step |
|---|---|---|
| Critical | Pico underside and cable keepouts were imported in stale placement coordinates | Corrected 18 relevant areas, removed five wireless-only areas, detoured one I2C trace. Review actual module land pattern and native keepout DRC. |
| Critical | Hardware fault, latch and brownout timing remain untested | Selective datasheet check: TPS3431 WDO and ENOUT open-drain outputs may be combined as specified by manufacturer; TMUX1574 selection and enable must match schematic and firmware. Run timing/fault checks and controlled physical bring-up. |
| High | In1 ground reference was not filled | In1 exclusively contains GND tracks. Define ground zones on all four layers, inner local 3.3 V island, and 16 stitch vias. Native refill and return-path review required. |
| High | Drill-to-copper previous target not met | 133 via cases under 0.30 mm, min 0.2829 mm. Revised via target 0.25 mm, component-hole target remains 0.30 mm. Confirm custom rule behavior and fabrication acceptance. |
| High | Copper power path resistance and thermal constraints | Wider sections and track simplification implemented. Review narrow entries, selector harness, shunt Kelvin geometry and voltage loss with actual stackup. |
| High | Source and assembly validation incomplete | Confirm all manufacturer part numbers, stock, pad patterns, paste, mask, external controls and assembly process. |
| Medium | Board compaction limited by module, axial loads and existing routed placement | Modest 3.54% envelope reduction; more aggressive compaction requires new placement and rerouting, preferably with SMT load thermal requalification. |
| Medium | Schematic/readability | Reflowed nine pages, four fit A4. Native visual inspection still needed. |
| Medium | RF and EMC | Non-wireless Pico 2 has no antenna requirement. Preserve ground reference and avoid radiating loops; no RF simulation or EMC compliance claimed. |

## Copper and thermal estimates

At 20°C with nominal outer 35 µm and inner 17.4 µm copper, summing the individual rectangular segment resistances along each named net (rho L / wt) gives: DUT_SUPPLY_5V 6.01 mΩ, VIN_FUSED 7.85 mΩ, VIN_PROT 88.45 mΩ, SW_OUT 13.80 mΩ, MON_OUT 6.31 mΩ, DUT_OUT 105.96 mΩ. The sum 228.38 mΩ would correspond to approximately 80 mV at 350 mA **if every segment carried full load current**. This is a deliberately conservative track-only branch-sum estimate, not an extracted effective resistance; it excludes vias, return, switch, fuse, shunt and connector losses. Filled copper can change the effective resistance. Verify actual end-to-end drop. REF_BUS branch sum 157.74 mΩ.

Kelvin traces are separate nets; total routed branch lengths are 14.82 and 26.65 mm, not the physical differential pair length. For future major layout redesign, prioritise short symmetric Kelvin fanout and shorter ADC paths (current 31.90, input voltage 30.75, load voltage 41.82 mm total net lengths). These lengths are not equivalent to delay-matched routing.

At 5.1 V and -1% load resistance, ideal resistor dissipation: 100 Ω branch 0.263 W, 22 Ω branch 1.194 W, combined about 1.457 W. Actual temperature and enclosure airflow are unknown; copper spreading, thermal reliefs, resistor body temperatures and temperature-sensor correlation require validation. No thermal or EMC simulation was run.

10 kHz nominal fast-path bandwidth and 100 kS/s/channel are targets. Sequential RP2350 ADC timing, channel settling, anti-alias rejection, calibration and noise require real measurement; no claim of simultaneous sampling.

## References for selective review

- Raspberry Pi Pico 2: https://www.raspberrypi.com/products/raspberry-pi-pico-2/ and hardware datasheet / carrier design guidance.
- TI TPS3431: https://www.ti.com/product/TPS3431
- TI TMUX1574: https://www.ti.com/product/TMUX1574
- Manufacturing capability reference: https://jlcpcb.com/capabilities/pcb-capabilities/
- KiCad 10 CLI: https://docs.kicad.org/10.0/en/cli/cli.html

## Scope of evidence

The routing audit uses the inherited pad-geometry model and actual explicit track/via shapes. It is not an independent native footprint, assembly, solder-mask, rule-area, copper-fill or drill-slot certification. All 406 intended pin mappings and 69 net connectivity checks passed in their respective local models. Boolean tests do not substitute for electrical timing or physical testing. No stock reservation, native rule-check execution, physical tests or manufacturing approval. Prior Rev C review is retained for history.
