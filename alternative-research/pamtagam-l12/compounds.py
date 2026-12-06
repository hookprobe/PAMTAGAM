"""Shape investigation: which groups of 2-4 face-to-face pieces form ONE convex solid in the grown structure?
(e.g. PAMTAGAM's 4-body white house). Patch = centre ring + one neighbour ring, both layers."""
import numpy as np, itertools, pickle, sys
from scipy.spatial import ConvexHull
def contact(P, Q, tol=1e-6):
    hP = ConvexHull(P)
    for eq in hP.equations:
        on_p = np.abs(P @ eq[:3] + eq[3]) < tol; on_q = np.abs(Q @ eq[:3] + eq[3]) < tol
        if on_p.sum() >= 3 and on_q.sum() >= 3:
            # overlap of the two faces: test centroid of q-face inside p-face hull (2D) or vice versa
            n = eq[:3]; u = np.cross(n, [1, 0, 0] if abs(n[0]) < .9 else [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(n, u)
            A = np.c_[P[on_p] @ u, P[on_p] @ w]; B = np.c_[Q[on_q] @ u, Q[on_q] @ w]
            from matplotlib.path import Path
            ha = ConvexHull(A); pa = Path(A[ha.vertices]); hb = ConvexHull(B); pb = Path(B[hb.vertices])
            area = 0
            # sample-based overlap area check
            pts = np.r_[A, B].min(0) + np.random.default_rng(0).random((2000, 2)) * (np.r_[A, B].max(0) - np.r_[A, B].min(0))
            if (pa.contains_points(pts) & pb.contains_points(pts)).mean() > 0.002: return True
    return False
def catalogue(pieces, max_k=4):
    n = len(pieces); V = [p['V'] for p in pieces]; vol = [ConvexHull(v).volume for v in V]
    adj = {i: set() for i in range(n)}
    for i, j in itertools.combinations(range(n), 2):
        if np.linalg.norm(V[i].mean(0) - V[j].mean(0)) > 14: continue
        if contact(V[i], V[j]): adj[i].add(j); adj[j].add(i)
    seen = set(); found = {}
    def grow(S):
        key = tuple(sorted(S))
        if key in seen: return
        seen.add(key)
        if len(S) >= 2:
            U = np.vstack([V[i] for i in S]); hv = ConvexHull(U).volume; sv = sum(vol[i] for i in S)
            if abs(hv - sv) < 1e-6 * sv:
                names = tuple(sorted(pieces[i]['name'] for i in S))
                hullV = ConvexHull(U); nf = len({tuple(np.round(e, 6)) for e in hullV.equations})
                sig = (names, round(sv, 3), nf)
                found.setdefault(sig, []).append(key)
        if len(S) < max_k:
            for i in list(S):
                for j in adj[i]:
                    if j not in S: grow(S | {j})
    for i in range(n): grow({i})
    return found, adj
if __name__ == '__main__':
    which = sys.argv[1]
    if which == 'pamtagam':
        d = pickle.load(open(next(p for p in ('../../generator/rings_base.pkl', '../generator/rings_base.pkl', '../gen/rings_base.pkl') if __import__('os').path.exists(p)), 'rb')); R1, L, a, b = d['R1'], d['L'], d['a'], d['b']
        ring = [dict(name=p['name'], V=p['V']) for p in R1]
    else:
        D = pickle.load(open(f'{which}_growth.pkl', 'rb')); ring = D['ring']; a, L, b = [D['M']['params'][k] for k in 'aLb']
    TW = {'ESA': 'SAM', 'SAM': 'ESA', 'FLO': 'LEX', 'LEX': 'FLO', 'OMO': 'OSO', 'OSO': 'OMO', 'WEI': 'CHI', 'CHI': 'WEI'}
    patch = []
    for t in (np.zeros(3), np.array([0, 0, 2 * b])):
        for layer in (0, 1):
            for p in ring:
                V = p['V'] + t; nm = p['name']
                if layer: V = V * [1, -1, 1] + [0, 2 * L, 0]; nm = TW[nm]
                patch.append(dict(name=nm, V=V))
    found, adj = catalogue(patch)
    print(f'{which}: {len(patch)} pieces in the patch; convex compounds of 2-4 pieces (distinct by members, volume, faces):')
    for (names, sv, nf), occ in sorted(found.items(), key=lambda kv: (len(kv[0][0]), -kv[0][1])):
        print(f'   {len(names)} pieces {"+".join(names):28s} {sv:7.2f} m3, {nf:2d} faces, occurs {len(occ)}x')
    pickle.dump(found, open(f'compounds_{which}.pkl', 'wb'))
