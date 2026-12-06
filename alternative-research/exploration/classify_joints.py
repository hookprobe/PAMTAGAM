"""Step 1: how many geometrically different corner joints does the pod really have?
A corner joint is fixed by its 3 edge directions and the 3 faces between them (trihedral corner).
Signature = the 3 face angles (between edges) and 3 dihedral angles, compared up to rotation (and reflection)."""
import sys, numpy as np, itertools, json
sys.path[:0] = ['../../generator', '../generator', '../gen']
from pamtagam_generator import build
import pamtagam_box_joints as BJ
M = build(); TW = dict(ESA='SAM', FLO='LEX', OMO='OSO', WEI='CHI')
def corners(nm):
    s = M['rect'][nm][0]; V = s['V']; F = s['F']
    FN = []
    for f in F:
        P = V[f['v']]; n = np.zeros(3)
        for k in range(len(P)): n += np.cross(P[k], P[(k+1) % len(P)])
        FN.append(-n/np.linalg.norm(n))             # inward
    out = []
    for i in range(len(V)):
        fs = [fi for fi, f in enumerate(F) if i in f['v']]
        nb = set()
        for fi in fs:
            v = F[fi]['v']; k = v.index(i); nb |= {v[k-1], v[(k+1) % len(v)]}
        E = [V[j]-V[i] for j in sorted(nb)]; E = [e/np.linalg.norm(e) for e in E]
        out.append(dict(piece=nm, idx=i, edges=E, normals=[FN[f] for f in fs], pos=V[i]))
    return out
def signature(c):
    E = c['edges']; n = len(E)
    # cyclic order around the corner + handedness
    ang = lambda a, b: np.degrees(np.arccos(np.clip(a@b, -1, 1)))
    fa = sorted(round(ang(a, b), 2) for a, b in itertools.combinations(E, 2))
    hand = np.sign(np.linalg.det(np.array(E[:3]))) if n == 3 else 0
    # rotation-invariant ordered signature: for each cyclic rotation of edges, the 3 pair angles in order
    best = None
    for p in itertools.permutations(range(n)):
        Ep = [E[k] for k in p]
        if np.linalg.det(np.array(Ep)) < 0: continue       # keep orientation -> rotation classes
        key = tuple(round(ang(Ep[k], Ep[(k+1) % 3]), 2) for k in range(3))
        best = key if best is None or key < best else best
    bestm = None                                             # same with reflection allowed
    for p in itertools.permutations(range(n)):
        Ep = [E[k] for k in p]
        key = tuple(round(ang(Ep[k], Ep[(k+1) % 3]), 2) for k in range(3))
        bestm = key if bestm is None or key < bestm else bestm
    return dict(face_angles=fa, rot_class=best, refl_class=bestm, valence=n)
allc = []
for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
    for c in corners(nm): c.update(signature(c)); allc.append(c)
print('corners in half A:', len(allc), 'valence', set(c['valence'] for c in allc))
rot = {}; refl = {}
for c in allc:
    rot.setdefault(c['rot_class'], []).append(f"{c['piece']} J{c['idx']+1:02d}")
    refl.setdefault(c['refl_class'], []).append(f"{c['piece']} J{c['idx']+1:02d}")
print('distinct corner shapes (rotation only):', len(rot))
print('distinct corner shapes (mirror allowed):', len(refl))
chiral = sum(1 for k in rot if tuple(k[::-1]) not in rot and len(set(k)) == 3)
for k, v in sorted(refl.items(), key=lambda kv: -len(kv[1])): print('  ', k, len(v), v)
# all angle values used
fa = sorted({a for c in allc for a in c['face_angles']}); print('distinct face angles (deg):', len(fa), fa)
json.dump(dict(rot={str(k): v for k, v in rot.items()}, refl={str(k): v for k, v in refl.items()}, face_angles=fa), open('joint_classes.json', 'w'), indent=1)
