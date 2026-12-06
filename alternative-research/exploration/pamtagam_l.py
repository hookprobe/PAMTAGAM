"""PAMTAGAM-L: keep PAMTAGAM's pieces (ESA, FLO, OMO, WEI + mirrored twins) and its cut tree, but tilt P4 and P7 to
honeycomb-lattice planes (P2, P5, P6 already are). Plane offsets are fitted to the 6 corner coincidences that fix
PAMTAGAM today (least squares). Score: joint types (rotation classes, twins included) and how far the pieces move."""
import sys, itertools, json, pickle, numpy as np
sys.path[:0] = ['../../generator', '../generator', '../gen']
import pamtagam_generator as G
from lattice_normals import normals       # the 25 lattice plane normals
a, L, b, t5 = G.DEFAULT['a'], G.DEFAULT['L'], G.DEFAULT['b'], G.DEFAULT['theta5']
P0, c0, x0, _ = G.solve(a, L, b, t5)
def planes(n4, d4, n7, d7, h):
    P = {k: v for k, v in P0.items() if k in ('x0', 'xa', 'y0', 'yL', 'z0', 'zb', 'P2', 'P5')}
    P['P6'] = (np.array([0, 0, 1.]), h); P['P4'] = (n4, d4); P['P7'] = (n7, d7)
    for k in ('P6', 'P4', 'P7'):
        n, o = P[k]; P[k + 's'] = (n, 2 * n @ c0 - o)
    return P
def residual(P):
    ev = G._ev; meet = G._meet
    try:
        return np.array([ev(P, 'P7', np.array([a, 0, b])), ev(P, 'P7', meet(P, 'xa', 'P5', 'P4')), ev(P, 'P7', meet(P, 'P2', 'P5', 'P4')),
                         ev(P, 'P7', meet(P, 'yL', 'P2', 'P6s')), ev(P, 'P7', meet(P, 'xa', 'yL', 'P4s')), ev(P, 'P6s', meet(P, 'x0', 'P5', 'P4'))])
    except np.linalg.LinAlgError: return None
def fit(n4, n7):
    # residual is affine in (h, d4, d7): fit by least squares, starting from PAMTAGAM's offsets
    base = np.array([P0['P6'][1], 0, 0.]); f = lambda q: residual(planes(n4, q[1], n7, q[2], q[0]))
    q0 = np.array([P0['P6'][1], n4 @ c0, n7 @ c0]); r0 = f(q0)
    if r0 is None: return None
    J = np.array([(f(q0 + e) - r0) for e in np.eye(3)]).T
    q = q0 - np.linalg.lstsq(J, r0, rcond=None)[0]
    r = f(q); return q, r
def pieces(P):
    neg = lambda k: (-P[k][0], -P[k][1])
    box = [P[k] for k in ('x0', 'xa', 'y0', 'yL', 'z0', 'zb')]; Hh = box + [neg('P2')]
    cells = {'ESA': [Hh + [P['P5'], neg('P6'), P['P4']]], 'FLO': [Hh + [P['P5'], P['P6']], Hh + [P['P5'], neg('P6'), neg('P4')]],
             'OMO': [Hh + [neg('P5'), P['P7']]], 'WEI': [Hh + [neg('P5'), neg('P7')]]}
    out = {}
    for nm, parts in cells.items():
        sub = []
        for HS in parts:
            try: V, F = G._cell(HS)
            except Exception: return None
            if len(V) < 4: return None
            sub.append(dict(V=V, F=F, vol=G._vol(V, F)))
        try: m = G._merge(sub) if len(sub) > 1 else sub[0]
        except Exception: return None
        m['vol'] = sum(s['vol'] for s in sub); out[nm] = m
    return out
def corner_edges(V, F):
    out = []
    for i in range(len(V)):
        nb = set()
        for f in F:
            v = f['v']
            if i in v: k = v.index(i); nb |= {v[k - 1], v[(k + 1) % len(v)]}
        out.append(np.array([(V[j] - V[i]) / np.linalg.norm(V[j] - V[i]) for j in sorted(nb)]))
    return out
def key(E):
    n = len(E); best = None
    for p in itertools.permutations(range(n)):
        Ep = E[list(p)]
        if n == 3 and np.linalg.det(Ep) < 0: continue
        k = (n,) + tuple(np.round((Ep @ Ep.T)[np.triu_indices(n, 1)], 5))
        best = k if best is None or k < best else best
    return best
def joint_types(pcs):
    ks = set(); nc = 0
    for m in pcs.values():
        for E in corner_edges(m['V'], m['F']):
            ks.add(key(E)); ks.add(key(E * [-1, 1, 1])); nc += 1
    return ks, nc
ref = pieces(P0); ref_types, _ = joint_types(ref)
if __name__ == '__main__':
    print('check: PAMTAGAM today ->', len(ref_types), 'joint types (expected 40)')
    res = []
    lat4 = [n for n in normals]; 
    for n4 in lat4:
        for n7 in normals:
            for s4 in (1, -1):
                for s7 in (1, -1):
                    N4, N7 = n4 * s4, n7 * s7
                    if N4 @ P0['P4'][0] < 0.5 or N7 @ P0['P7'][0] < 0.5: continue     # stay near PAMTAGAM's tilt
                    ft = fit(N4, N7)
                    if ft is None: continue
                    q, r = ft; P = planes(N4, q[1], N7, q[2], q[0]); pc = pieces(P)
                    if pc is None: continue
                    vols = {k: v['vol'] for k, v in pc.items()}
                    if min(vols.values()) < 5 or abs(sum(vols.values()) - 187.635) > 1e-3: continue
                    ks, nc = joint_types(pc)
                    dv = max(abs(vols[k] - ref[k]['vol']) / ref[k]['vol'] for k in vols)
                    held = int((np.abs(r) < 1e-6).sum())
                    tilt4 = np.degrees(np.arccos(min(1, abs(N4 @ P0['P4'][0])))); tilt7 = np.degrees(np.arccos(min(1, abs(N7 @ P0['P7'][0]))))
                    res.append(dict(types=len(ks), vol_change=dv, held=held, tilt4=tilt4, tilt7=tilt7, n4=N4, n7=N7, q=q,
                                    vols=vols, faces={k: len(v['F']) for k, v in pc.items()}))
    print('lattice P4/P7 pairs tried:', len(res))
    res.sort(key=lambda r: (r['types'], r['vol_change']))
    for r in res[:12]:
        print(f"types {r['types']:2d} | coincidences held {r['held']}/6 | P4 turned {r['tilt4']:5.2f} deg, P7 {r['tilt7']:5.2f} deg | worst volume change {100*r['vol_change']:5.1f}% | vols " + ', '.join(f"{k} {v:.1f}" for k, v in r['vols'].items()))
    best_close = sorted(res, key=lambda r: (r['vol_change'], r['types']))[:5]
    print('closest to PAMTAGAM:')
    for r in best_close: print(f"   types {r['types']} | held {r['held']}/6 | P4 {r['tilt4']:.2f} deg, P7 {r['tilt7']:.2f} deg | worst volume change {100*r['vol_change']:.1f}%")
    pickle.dump(res, open('pamtagam_l.pkl', 'wb'))
