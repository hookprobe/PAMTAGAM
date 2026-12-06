import numpy as np, itertools, json, pickle, time
from recut_search import *
from multiprocessing import Pool
e19 = np.radians(19.4712206); dirs = [np.array([0, 1., 0])]
for az in range(0, 180, 30): dirs.append(np.array([np.cos(np.radians(az)), 0, np.sin(np.radians(az))]))
for az in (0, 60, 120):
    for s in (1, -1): dirs.append(np.array([np.cos(e19)*np.cos(np.radians(az)), s*np.sin(e19), np.cos(e19)*np.sin(np.radians(az))]))
normals = []
for d1, d2 in itertools.combinations(dirs, 2):
    n = np.cross(d1, d2)
    if np.linalg.norm(n) < 1e-9: continue
    n /= np.linalg.norm(n); n = n if n[np.argmax(np.abs(n) > 1e-9)] > 0 else -n
    if not any(np.allclose(n, m, atol=1e-9) for m in normals): normals.append(n)
base = cell(H); Vb = base['V']
pts = list(Vb)
for i, j in itertools.combinations(range(len(Vb)), 2): pts.append((Vb[i] + Vb[j]) / 2)
cen = Vb.mean(0); pts.append(cen)
for y in (L/3, 2*L/3): pts += [np.array([p[0], y, p[2]]) for p in Vb if abs(p[1]) < 1e-9]
pts = np.unique(np.round(np.array(pts), 9), axis=0)
planes = {}
for n in normals:
    for p in pts:
        d = round(float(n @ p), 6); planes[(tuple(np.round(n, 9)), d)] = (n, d)
planes = list(planes.values())
def split(hss, pl):
    n, d = pl; A = cell(hss + [np.r_[n, -d]]); B = cell(hss + [np.r_[-n, d]])
    return A, B
Vtot = base['vol']
def good(c): return c is not None and c['vol'] >= 0.12 * Vtot
cuts1 = []
for pl in planes:
    A_, B_ = split(H, pl)
    if good(A_) and good(B_): cuts1.append((pl, A_, B_))
print('lattice normals', len(normals), 'points', len(pts), 'planes', len(planes), 'first cuts that split H usefully', len(cuts1))
def child_options(c):
    res = []
    for pl in planes:
        A_, B_ = split(list(c['hs']), pl)
        if good(A_) and good(B_):
            ks, _ = joint_types([A_, B_]); res.append((len(ks), pl, A_, B_, ks))
    res.sort(key=lambda r: r[0]); return res[:25]
def eval_first(i):
    pl, A_, B_ = cuts1[i]
    oa, ob = child_options(A_), child_options(B_)
    best = []
    for ra in oa:
        for rb in ob:
            ks = ra[4] | rb[4]; cells = [ra[2], ra[3], rb[2], rb[3]]
            slanted = sum(1 for p in (pl, ra[1], rb[1]) if abs(p[0][1]) > 1e-6 and abs(abs(p[0][1]) - 1) > 1e-6)
            vols = sorted(round(c['vol'], 2) for c in cells)
            best.append((len(ks), slanted, vols, (pl, ra[1], rb[1])))
    return best
t = time.time()
with Pool(4) as P: R = P.map(eval_first, range(len(cuts1)))
allr = [r for rr in R for r in rr]
print('designs evaluated', len(allr), 'in %.0f s' % (time.time() - t))
pickle.dump(dict(allr=allr, planes=planes), open('recut_results.pkl', 'wb'))
for s in (0, 1, 2, 3):
    c = [r for r in allr if r[1] >= s]
    if not c: continue
    m = min(r[0] for r in c); print(f'with >= {s} slanted cut(s): fewest joint types {m}  ({sum(1 for r in c if r[0]==m)} designs)')
