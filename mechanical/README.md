# SmartBench Pro open bench base

`smartbench_open_base.step` is a valid CAD solid and `smartbench_open_base.stl` is the printable mesh; `build_fixture.py` is the parametric generator. Nominal 94 × 68 × 11 mm, 4 mm floor, 7 mm standoff height and 3.4 mm bores; four board mounting centres measured directly from H1–H4. The bottom has 6.8 mm diameter × 2.6 mm deep fastener recesses. Use nonconductive material and verify actual M3 fasteners, washers, connector access, underside component height, thermal margins and print shrinkage. No screws/hardware are supplied by the PCB file.

This is an open bench fixture, not a protective enclosure. It leaves the load resistors exposed and is not a thermal, fire, ESD or touch-safety certification. Do not use a combustible support near hot resistors without physical qualification. The filled copper zones, assembled board and actual fastener geometry must be checked. `mechanical_check.json` reports the solid validity and modeled underside geometry near each support, not a complete collision or thermal simulation.

Regenerate: `python -m pip install cadquery shapely`, then `python mechanical/build_fixture.py`.
