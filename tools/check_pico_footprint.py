"""Regression test: carrier rule areas must stay aligned to the Pico 2 footprint.

The reference library retains the complete portable footprint. The active library
uses board-level underside rule areas; do not move U1 without moving those rules.
This is independent of, and does not replace, native KiCad DRC.
"""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from sbparse import parse, kids, get, val, unq, ref

root = Path(__file__).resolve().parents[1]
board = parse((root / "smartbench-pro-rev-b.kicad_pcb").read_text())
u1 = next(f for f in kids(board, "footprint") if ref(f) == "U1")
libname = "RaspberryPi_Pico_Common_SMD.kicad_mod"
portable = parse((root / "libraries/reference" / libname).read_text())
active = parse((root / "libraries/SmartBench.pretty" / libname).read_text())
at = get(u1, "at")
dx, dy = map(float, at[1:3])
assert len(at) == 3 or float(at[3]) == 0, "U1 orientation changed"

def canonical(v):
    if isinstance(v, list):
        if v and v[0] == "at" and len(v) == 3:
            v = v + ["0"]
        return tuple(canonical(x) for x in v)
    try:
        return round(float(v), 6)
    except (ValueError, TypeError):
        return v

def norm(v, board_zone=False):
    v = deepcopy(v)
    v = [x for x in v if not (isinstance(x, list) and x[0] in
                            ("net", "pinfunction", "pintype", "uuid", "tstamp"))]
    if board_zone:
        def shift(x):
            if isinstance(x, list):
                if x and x[0] in ("xy", "start", "mid", "end") and len(x) == 3:
                    x[1] = str(float(x[1]) - dx)
                    x[2] = str(float(x[2]) - dy)
                else:
                    for y in x:
                        shift(y)
        shift(get(v, "polygon"))
    return canonical(v)

original = {val(z, "uuid"): z for z in kids(portable, "zone")}
assert len(original) == 18, "reference must contain 18 regions"
board_rules = [z for z in kids(board, "zone") if val(z, "uuid") in original]
inside_rules = kids(u1, "zone")
all_rules = board_rules + inside_rules
assert len(all_rules) == 18
assert len({val(z, "uuid") for z in all_rules}) == 18
for z in all_rules:
    uid = val(z, "uuid")
    assert uid in original
    assert norm(z, True) == norm(original[uid]), f"Rule area moved or changed: {uid}"
for kind in ("pad", "fp_line", "fp_arc", "fp_circle", "fp_rect", "fp_poly", "fp_text", "model"):
    expected = Counter(norm(x) for x in kids(portable, kind))
    assert Counter(norm(x) for x in kids(u1, kind)) == expected, kind
    assert Counter(norm(x) for x in kids(active, kind)) == expected, kind
assert Counter(norm(z) for z in kids(active, "zone")) == Counter(norm(z, True) for z in inside_rules)
for item in (u1, active, portable):
    ids = {val(x, "uuid") for x in item if isinstance(x, list)}
    assert all(unq(v) in ids for g in kids(item, "group") for v in get(g, "members")[1:]), "Dangling group reference"
print(f"18 Pico rule areas match reference: {len(board_rules)} board-level, {len(inside_rules)} footprint-level")
print("84 pad definitions and all footprint graphics match the reference.")
