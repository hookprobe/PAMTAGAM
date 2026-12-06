"""Rounded L14H master: fillet every edge of all 8 pieces with radius edge_r (a parameter you can change in SolidCraft).
Usage: SCALE=1 python3 roundmaster.py R_mm out.json"""
import sys, os, json, numpy as np
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../l14')]
from l14h_generator import build
R = float(sys.argv[1]); SC = 1000 / float(os.environ.get('SCALE', '1')); M = build()
C = [{"command": "parameters.add", "params": {"name": "edge_r", "expression": f"{R} mm"}}]
nm8 = {**{k: k for k in M['TWIN']}, **{v: v for v in M['TWIN'].values()}}
for nm in ('ESA', 'FLO', 'OMO', 'WEI', 'SAM', 'LEX', 'OSO', 'CHI'):
    s = M['rect'][nm][0]; V = s['V'] * SC; E = set()
    for f in s['F']:
        v = f['v']; E |= {tuple(sorted((v[k], v[(k + 1) % len(v)]))) for k in range(len(v))}
    C.append({"command": "solid.fillet", "params": {"body": nm, "edges": [{"body": nm, "index": k} for k in range(len(E))],
              "radius": "edge_r", "tangent_chain": False, "name": f"Round {nm} edges"}})
json.dump(C, open(sys.argv[2], 'w'))
