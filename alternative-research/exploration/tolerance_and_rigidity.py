"""Step 4:
(a) If a joint may be off by a few degrees (the stick's play in its bore and its bending absorb it), how many joint
    types are left? Cluster the 40 corner types by the max angle error of the best rotation between them.
(b) Can the corner joints go entirely? Faces rigid + one universal edge hinge: is each piece rigid?
    Cauchy (1813): a convex polyhedron with rigid faces is rigid. FLO is not convex, so test it numerically:
    infinitesimal rigidity of the bar framework (triangulated faces), rank of the rigidity matrix = 3V - 6."""
import sys, pickle, numpy as np, itertools, json
sys.path[:0] = ['../../generator', '../generator', '../gen']
from pamtagam_generator import build
H = pickle.load(open('hub_cover.pkl', 'rb')); types = H['types']
def best_err(A, B):
    """max angle (deg) between matched edges after the best rotation (Kabsch over the 3 orientation-keeping matchings)."""
    best = 1e9
    for p in itertools.permutations(range(3)):
        Bp = B[list(p)]
        if np.sign(np.linalg.det(A)) != np.sign(np.linalg.det(Bp)): continue
        U, S, Vt = np.linalg.svd(Bp.T @ A); d = np.sign(np.linalg.det(U @ Vt)); R = U @ np.diag([1, 1, d]) @ Vt
        err = max(np.degrees(np.arccos(np.clip((R @ a) @ b, -1, 1))) for a, b in zip(A, Bp)) if d > 0 else 1e9
        best = min(best, err)
    return best
n = len(types); D = np.array([[best_err(types[i]['E'], types[j]['E']) for j in range(n)] for i in range(n)])
from scipy.optimize import milp, LinearConstraint, Bounds
res_tol = {}
for tol in (0.5, 1, 2, 3, 5, 8):
    C = (D <= tol + 1e-9).astype(float)          # type j can stand in for type i (one shared print)
    r = milp(np.ones(n), constraints=LinearConstraint(C, lb=1, ub=np.inf), integrality=np.ones(n), bounds=Bounds(0, 1))
    res_tol[tol] = int(round(r.fun)); print(f'joint types if every corner may be off by <= {tol} deg: {res_tol[tol]}')
# (b) rigidity
M = build(); out = {}
for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
    s = M['rect'][nm][0]; V = s['V']; F = s['F']; nV = len(V)
    bars = set()
    for f in F:
        v = f['v']
        for k in range(len(v)): bars.add(tuple(sorted((v[k], v[(k+1) % len(v)]))))
        for k in range(1, len(v) - 1):                 # triangulate the face: rigid panel
            bars.add(tuple(sorted((v[0], v[k]))))
            bars.add(tuple(sorted((v[0], v[k+1]))))
    R = np.zeros((len(bars), 3 * nV))
    for r_, (i, j) in enumerate(bars):
        d = V[i] - V[j]; R[r_, 3*i:3*i+3] = d; R[r_, 3*j:3*j+3] = -d
    rank = np.linalg.matrix_rank(R, tol=1e-9); need = 3 * nV - 6
    # convexity
    from scipy.spatial import ConvexHull
    convex = abs(ConvexHull(V).volume - sum(x['vol'] for x in M['rect'][nm])) < 1e-9
    # dihedral angles
    FN = []
    for f in F:
        P = V[f['v']]; nn = np.zeros(3)
        for k in range(len(P)): nn += np.cross(P[k], P[(k+1) % len(P)])
        FN.append(nn / np.linalg.norm(nn))
    E = {}
    for fi, f in enumerate(F):
        v = f['v']
        for k in range(len(v)): E.setdefault(tuple(sorted((v[k], v[(k+1) % len(v)]))), []).append(fi)
    dih = []
    for e, fs in E.items():
        a = np.degrees(np.arccos(np.clip(-FN[fs[0]] @ FN[fs[1]], -1, 1)))
        far = [V[v] for v in F[fs[1]]['v'] if v not in e]; conv = max((p - V[e[0]]) @ (-FN[fs[0]]) for p in far) > 1e-9
        dih.append(round(a if conv else 360 - a, 2))
    out[nm] = dict(convex=bool(convex), V=nV, edges=len(E), rank=int(rank), needed=need, rigid=bool(rank == need), dihedrals=sorted(dih))
    print(f"{nm}: convex {convex}, rigidity matrix rank {rank} of {need} needed -> {'RIGID' if rank == need else 'FLEXIBLE'} with rigid panels + hinged edges; dihedrals {sorted(set(dih))}")
alld = sorted({d for o in out.values() for d in o['dihedrals']})
print('distinct edge (dihedral) angles over the 4 pieces:', len(alld), alld)
json.dump(dict(tolerance=res_tol, rigidity=out, dihedrals=alld, D=D.round(3).tolist()), open('tolerance_rigidity.json', 'w'), indent=1)
