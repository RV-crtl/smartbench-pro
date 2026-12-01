#!/usr/bin/env python3
"""Reference-load envelope and screening sensitivity, analytical only."""
import csv,math,pathlib,json
out=pathlib.Path(__file__).parent
rows=[]
# Host self-test uses 10k bleed, 40k divider. Conditional ideal envelope.
for tol in (.01,.05):
 for state in range(4):
  resistors=[10000.,40000.]+([100.] if state&1 else [])+([22.] if state&2 else [])
  g=sum(1/r for r in resistors)
  lo=4.9*sum(1/(r*(1+tol)) for r in resistors)
  hi=5.1*sum(1/(r*(1-tol)) for r in resistors)
  # At a measured vref of 5 V, assess resistor-only residual vs host screen.
  nom=5*g;limit=.03*nom+.001;worst=max(nom/(1-tol)-nom,nom-nom/(1+tol))
  rows.append(dict(tolerance_assumed_pct=100*tol,state=state,nominal_mA=1000*nom,minimum_mA=1000*lo,maximum_mA=1000*hi,max_load_power_W=5.1**2*sum(1/(r*(1-tol)) for r in resistors if r in (100.,22.)),resistor_only_worst_residual_mA=1000*worst,host_screen_mA=1000*limit,resistor_only_within_screen=worst<=limit))
with (out/'reference_envelope.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
assert max(r['maximum_mA'] for r in rows)<350
print(json.dumps(rows,indent=2))
