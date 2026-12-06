"""Alternative research: re-cut the PAMTAGAM block (a : b : L = 3 : 5.2 : 7.3) so that every piece uses as few joint
types as possible, while keeping the same outer pod (so the triangular pod, the hexagonal ring and the honeycomb stay).
Frame as the generator: x depth a, y vertical L, z width b. Half A = x/a + z/b >= 1 (a 30-60-90 triangle x L prism).
Twins = mirror across x = a (the triangular pod), as in the complex.
Joint type = trihedral corner shape up to rotation (mirror prints count separately)."""
import numpy as np, itertools, json, sys
from scipy.spatial import HalfspaceIntersection, ConvexHull
a = 4.468402408393108; L = 10.8512; b = 7.7395
# half-block H as halfspaces A x + c <= 0
def hs(n, p):           # keep side n.(x-p) <= 0
    n = np.asarray(n, float); return np.r_[n, -n @ np.asarray(p, float)]
H = [hs([1,0,0],[a,0,0]), hs([0,-1,0],[0,0,0]), hs([0,1,0],[0,L,0]), hs([0,0,1],[0,0,b]),
     hs([-1/a,0,-1/b],[a,0,0])]                         # x/a + z/b >= 1
def cell(hss):
    A = np.array(hss)
    # interior point via LP (Chebyshev centre)
    from scipy.optimize import linprog
    nrm = np.linalg.norm(A[:, :3], axis=1)
    r = linprog([0,0,0,-1], A_ub=np.c_[A[:, :3], nrm], b_ub=-A[:, 3], bounds=[(None,None)]*3+[(0,None)], method='highs')
    if not r.success or r.x[3] < 1e-3: return None
    try: h = HalfspaceIntersection(A, r.x[:3])
    except Exception: return None
    V = h.intersections; V = V[np.unique(np.round(V, 9), axis=0, return_index=True)[1]]
    ch = ConvexHull(V); return dict(V=V, vol=ch.volume, hs=A)
def corners(c):
    V, A = c['V'], c['hs']; out = []
    for v in V:
        act = [k for k in range(len(A)) if abs(A[k, :3] @ v + A[k, 3]) < 1e-7]
        # neighbours: vertices sharing >= 2 active planes with v
        nb = [w for w in V if np.linalg.norm(w - v) > 1e-9 and sum(abs(A[k, :3] @ w + A[k, 3]) < 1e-7 for k in act) >= 2]
        E = np.array([(w - v) / np.linalg.norm(w - v) for w in nb])
        out.append(E)
    return out
def key(E):
    """rotation class of a corner: canonical over orientation-keeping orderings of its edge Gram matrix."""
    n = len(E); best = None
    for p in itertools.permutations(range(n)):
        Ep = E[list(p)]
        if n == 3 and np.linalg.det(Ep) < 0: continue
        k = tuple(np.round((Ep @ Ep.T)[np.triu_indices(n, 1)], 5))
        best = k if best is None or k < best else best
    return (n, best)
def mirror(E): return E * [-1, 1, 1]
def joint_types(cells):
    ks = set(); n = 0
    for c in cells:
        for E in corners(c):
            ks.add(key(E)); ks.add(key(mirror(E))); n += 2
    return ks, n
if __name__ == '__main__':
    base = cell(H); print('half block volume', round(base['vol'], 3), '(PAMTAGAM half pod 187.6)')
