"""Shape quality of L14: watertight solids, tiny edges/faces, and 'noise' in growth =
corner points of neighbouring pieces that almost but not exactly meet, and contact faces whose outlines do not match."""
import numpy as np, itertools, pickle, sys
from scipy.spatial import cKDTree, ConvexHull
import trimesh
from l14h_generator import build
def piece_mesh(V, F):
    tris = []
    for f in F:
        v = f['v']
        for k in range(1, len(v) - 1): tris.append([v[0], v[k], v[k+1]])
    return trimesh.Trimesh(V, tris, process=False)
def quality(M, verbose=True):
    rep = {}
    for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
        s = M['rect'][nm][0]; V, F = s['V'], s['F']; m = piece_mesh(V, F)
        E = set()
        for f in F:
            v = f['v']
            for k in range(len(v)): E.add(tuple(sorted((v[k], v[(k+1) % len(v)]))))
        el = min(np.linalg.norm(V[i] - V[j]) for i, j in E)
        fa = min(piece_mesh(V, [f]).area for f in F)
        ang = []
        for f in F:
            P = V[f['v']]
            for k in range(len(P)):
                u, w = P[k-1] - P[k], P[(k+1) % len(P)] - P[k]; ang.append(np.degrees(np.arccos(np.clip(u @ w / np.linalg.norm(u) / np.linalg.norm(w), -1, 1))))
        rep[nm] = dict(watertight=bool(m.is_watertight), winding=bool(m.is_winding_consistent), volume=float(m.volume), euler=int(len(V) - len(E) + len(F)),
                       min_edge=float(el), min_face=float(fa), min_angle=float(min(ang)))
        if verbose: print(f"{nm}: watertight {m.is_watertight}, consistent {m.is_winding_consistent}, V-E+F = {len(V)-len(E)+len(F)}, min edge {el*1000:.0f} mm, min face {fa:.3f} m2, min face angle {min(ang):.2f} deg")
    return rep
def near_misses(pieces, lo=1e-6, hi=0.25):
    """distinct corner points closer than `hi` (m) but not identical: the 'noise' in a grown structure."""
    P = np.vstack([V for V in pieces]); T = cKDTree(P); pairs = T.query_pairs(hi); out = []
    for i, j in pairs:
        d = np.linalg.norm(P[i] - P[j])
        if d > lo: out.append(d)
    return sorted(out)
def t_junctions(pieces, tol=1e-6):
    """corners of one piece lying inside an edge of a neighbour (edges that do not line up)."""
    n = 0
    allE = []
    for V, F in pieces:
        for f in F:
            v = f['v']
            for k in range(len(v)): allE.append((V[v[k]], V[v[(k+1) % len(v)]]))
    pts = np.unique(np.round(np.vstack([V for V, _ in pieces]), 7), axis=0); T = cKDTree(pts)
    for p, q in allE:
        L = np.linalg.norm(q - p); u = (q - p) / L
        for i in T.query_ball_point((p + q) / 2, L / 2 + 1e-6):
            x = pts[i]; t = (x - p) @ u
            if tol < t < L - tol and np.linalg.norm(x - p - t * u) < tol: n += 1
    return n
if __name__ == '__main__':
    M = build(); quality(M)
    D = pickle.load(open('l14h_growth.pkl', 'rb'))
    ringV = [p['V'] for p in D['ring']]; nm = near_misses(ringV)
    print('ring: near-miss corner pairs (0 < d < 25 cm):', len(nm), ('closest %.1f mm' % (1000 * nm[0])) if nm else '')
