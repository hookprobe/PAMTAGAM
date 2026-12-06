"""Growth checks for PAMTAGAM-L14: the three pods, the ring, two layers, the 7-ring complex, white houses, joint points."""
import numpy as np, itertools, json, pickle
from scipy.spatial import ConvexHull, cKDTree
from scipy.optimize import linprog
from l14h_generator import build
M = build(); a, L, b = M['params']['a'], M['params']['L'], M['params']['b']
def reflect(X, n, o): return X - 2*np.outer(X @ n - o, n)
nA, oA = np.array([1., 0, 0]), a; n2 = np.array(M['planes']['P2'][0]); o2 = M['planes']['P2'][1]
TW = {'ESA': 'SAM', 'SAM': 'ESA', 'FLO': 'LEX', 'LEX': 'FLO', 'OMO': 'OSO', 'OSO': 'OMO', 'WEI': 'CHI', 'CHI': 'WEI'}
ring = []
for k in range(6):
    for mir in (False, True):
        for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
            V = M['rect'][nm][0]['V'].copy()
            if mir: V = reflect(V, nA, oA)
            for _ in range(k): V = reflect(reflect(V, nA, oA), n2, o2)
            ring.append(dict(name=TW[nm] if mir else nm, V=V, sector=k))
ax = np.array([a, 0, 0.])
def rotY(P, th):
    c, s = np.cos(th), np.sin(th); X = P - ax; return np.c_[c*X[:, 0] + s*X[:, 2], X[:, 1], -s*X[:, 0] + c*X[:, 2]] + ax
centres = [np.zeros(3)] + [rotY(np.array([[a, 0, 2*b]]), np.radians(60*k))[0] - ax for k in range(6)]
cx = []
for ri, t in enumerate(centres):
    for layer in (0, 1):
        for p in ring:
            V = p['V'] + t; nm = p['name']
            if layer: V = V*[1, -1, 1] + [0, 2*L, 0]; nm = TW[nm]
            cx.append(dict(name=nm, V=V, ring=ri, layer=layer, sector=p['sector']))
def hull_hs(V):
    h = ConvexHull(V); return h.equations
def overlap(P, Q):
    """True if the convex pieces P and Q share interior volume (LP: max common inner margin > 1e-7)."""
    A = np.r_[hull_hs(P), hull_hs(Q)]
    r = linprog([0, 0, 0, -1], A_ub=np.c_[A[:, :3], np.ones(len(A))], b_ub=-A[:, 3], bounds=[(None, None)]*3 + [(None, 1)], method='highs')
    return r.success and -r.fun > 1e-7
vol = lambda V: ConvexHull(V).volume
res = {}
# pods
for pod in ('rect', 'tri', 'toy'):
    pcs = [s[0]['V'] for s in M[pod].values()]
    res[pod] = dict(pieces=len(pcs), volume=round(sum(vol(V) for V in pcs), 4), convex_union=round(ConvexHull(np.vstack(pcs)).volume, 4),
                    overlaps=sum(overlap(P, Q) for P, Q in itertools.combinations(pcs, 2)))
print('pods:', res)
# ring
rv = [p['V'] for p in ring]
ov = sum(overlap(P, Q) for P, Q in itertools.combinations(rv, 2))
hexvol = 6 * res['tri']['volume']
print(f"ring: {len(rv)} pieces, volume {sum(vol(V) for V in rv):.3f} m3 (6 triangular pods {hexvol:.3f}), hexagon hull {ConvexHull(np.vstack(rv)).volume:.3f}, overlapping pairs {ov}")
# complex overlaps: only pairs whose boxes intersect
cv = [p['V'] for p in cx]; lo = np.array([V.min(0) for V in cv]); hi = np.array([V.max(0) for V in cv])
cand = [(i, j) for i, j in itertools.combinations(range(len(cv)), 2) if np.all(lo[i] < hi[j] - 1e-6) and np.all(lo[j] < hi[i] - 1e-6)]
ovc = sum(overlap(cv[i], cv[j]) for i, j in cand)
print(f"complex: {len(cv)} pieces, total {sum(vol(V) for V in cv):.2f} m3, candidate pairs {len(cand)}, overlapping pairs {ovc}")
# white houses: the pieces of two neighbouring rings that touch their shared face
def on_plane(V, n, o): return np.sum(np.abs(V @ n - o) < 1e-6)
groups = []
for i, j in itertools.combinations(range(7), 2):
    d = centres[j] - centres[i]
    if abs(np.linalg.norm(d) - 2*b) > 1e-6: continue
    n = d / np.linalg.norm(d); o = n @ (ax + centres[i]) + b
    for layer in (0, 1):
        g = [p for p in cx if p['layer'] == layer and p['ring'] in (i, j) and on_plane(p['V'], n, o) >= 3]
        groups.append(g)
shapes = {}
for g in groups:
    for fam in (('ESA', 'SAM'), ('OMO', 'OSO')):
        sel = [p for p in g if p['name'] in fam]
        if not sel: continue
        V = np.vstack([p['V'] for p in sel]); s = sum(vol(p['V']) for p in sel)
        k = (fam, len(sel), abs(ConvexHull(V).volume - s) < 1e-6); shapes[k] = shapes.get(k, 0) + 1
print('pieces on the faces two rings share (per face, per layer):')
for (fam, n, convex), c in shapes.items():
    print(f"   {c:2d} x {n} {'/'.join(fam)} bodies -> {'ONE CONVEX SOLID (white house)' if convex else 'not one convex solid'}")
# joint points
P = np.vstack(cv); own = np.concatenate([[k]*len(V) for k, V in enumerate(cv)]); T = cKDTree(P); seen = set(); share = []
for g in T.query_ball_point(P, 1e-6):
    k = tuple(sorted(g))
    if k in seen: continue
    seen.add(k); share.append(len(set(own[list(k)])))
from collections import Counter
print('joint points in the complex', len(share), 'pieces per point', dict(sorted(Counter(share).items())))
pickle.dump(dict(ring=ring, cx=cx, centres=centres, M=M), open('l14h_growth.pkl', 'wb'))
