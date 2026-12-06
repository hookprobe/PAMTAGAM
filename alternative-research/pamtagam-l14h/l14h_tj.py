import numpy as np, itertools
from scipy.spatial import cKDTree
from l14h_generator import build
TWb = {'SAM': 'ESA', 'LEX': 'FLO', 'OSO': 'OMO', 'CHI': 'WEI'}
def ring_of(M):
    a = M['params']['a']; P = M['planes']
    nA, oA = np.array([1., 0, 0]), a; n2 = np.array(P['P2'][0]); o2 = P['P2'][1]
    R = lambda X, n, o: X - 2*np.outer(X @ n - o, n)
    TW = {'ESA': 'SAM', 'FLO': 'LEX', 'OMO': 'OSO', 'WEI': 'CHI'}; out = []
    for k in range(6):
        for mir in (False, True):
            for nm in TW:
                V = M['rect'][nm][0]['V'].copy()
                if mir: V = R(V, nA, oA)
                for _ in range(k): V = R(R(V, nA, oA), n2, o2)
                out.append(dict(name=TW[nm] if mir else nm, V=V, F=M['rect'][nm][0]['F']))
    return out
def tj_count(pcs, tol=1e-6):
    P = np.vstack([p['V'] for p in pcs]); T = cKDTree(P); n = 0
    for p in pcs:
        V = p['V']
        for f in p['F']:
            v = f['v']
            for e in range(len(v)):
                A, B = V[v[e]], V[v[(e+1) % len(v)]]; Ln = np.linalg.norm(B - A); u = (B - A)/Ln
                for j in T.query_ball_point((A + B)/2, Ln/2 + 1e-6):
                    x = P[j]; t = (x - A) @ u
                    if tol < t < Ln - tol and np.linalg.norm(x - A - t*u) < tol: n += 1
    return n
