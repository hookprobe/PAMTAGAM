"""Kit A part lists per triangular pod: joint (cap) types, rail types, sticks."""
import sys, csv, numpy as np; sys.argv = sys.argv[:1]
from kitA import *
sys.path[:0] = ['../..', '../../l14']; from l14h_joints import types
M = build(); ks, _ = types(M); tid = {}
for k, (key, v) in enumerate(sorted(ks.items(), key=lambda kv: -len(kv[1])), 1):
    for x in v: tid[x] = f'J{k:02d}'
TW = M['TWIN']; rails = {}; sticks = []; panels = 0
for nm in PIECES:
    o = parts(nm, M); P, Lc = o['P'], o['Lc']
    for e, E_ in P['edges'].items():
        L0, L1 = Lc[(e[0], e)], Lc[(e[1], e)]; ln = E_['L'] - L0 - L1 - 2 * K['gap']
        key = (round(np.degrees(E_['alpha']), 1), round(ln, 1), tuple(sorted((round(L0, 1), round(L1, 1)))))
        rails.setdefault(key, []).extend([f'{nm} R{e[0]+1:02d}-{e[1]+1:02d}', f'{TW[nm]} R{e[0]+1:02d}-{e[1]+1:02d}'])
        h = E_['L'] - L0 - L1 + 2 * K['depth']; sticks.append((f'{nm} S{e[0]+1:02d}-{e[1]+1:02d}', f'{TW[nm]} S{e[0]+1:02d}-{e[1]+1:02d}', h))
    panels += 2 * len(P['faces'])
with open('rail_catalogue_1to30.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['rail type', 'prints per pod', 'edge angle (deg)', 'length (mm)', 'rails'])
    for k, (key, v) in enumerate(sorted(rails.items(), key=lambda kv: (-len(kv[1]), kv[0])), 1):
        w.writerow([f'R{k:02d}', len(v), key[0], key[1], ' '.join(v)])
with open('stick_cut_list_1to30.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['stick', 'twin', 'seat to seat (mm)', 'cut length (mm)'])
    for a, b, h in sticks: w.writerow([a, b, f'{h:.1f}', f'{h-0.5:.1f}'])
print('rail types', len(rails), 'rails', sum(len(v) for v in rails.values()), 'sticks', 2 * len(sticks),
      'total %.2f m' % (2 * sum(h for *_, h in sticks) / 1000), 'shortest %.1f' % min(h for *_, h in sticks), 'panels', panels)
