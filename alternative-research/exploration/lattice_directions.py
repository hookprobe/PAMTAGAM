"""Step 2: the edge directions and the nodes of the whole complex.
If all edges of all 672 pieces point along a few lattice directions, one universal hub (like a Zometool ball)
can serve every node."""
import sys, pickle, numpy as np, json, itertools
sys.path[:0] = ['../../generator', '../generator', '../gen']
from scipy.spatial import cKDTree
d = pickle.load(open(__import__('os').path.join('../../generator', 'rings_base.pkl'), 'rb')); R1, L, a, b = d['R1'], d['L'], d['a'], d['b']
TW = {'ESA':'SAM','SAM':'ESA','FLO':'LEX','LEX':'FLO','OMO':'OSO','OSO':'OMO','WEI':'CHI','CHI':'WEI'}
ax = np.array([a, 0, 0.])
def rotY(v, th):
    c, s = np.cos(th), np.sin(th); x, y, z = (v - ax).T; return np.c_[c*x + s*z, y, -s*x + c*z] + ax
centres = [np.zeros(3)] + [rotY(np.array([[a, 0, 2*b]]), np.radians(60*k))[0] - ax for k in range(6)]
pieces = []
for ri, t in enumerate(centres):
    for layer in (0, 1):
        for p in R1:
            V = p['V'] + t; nm = p['name']
            if layer: V = V*[1, -1, 1] + [0, 2*L, 0]; nm = TW[nm]
            E = set()
            for f in p['F']:
                v = f['v']
                for k in range(len(v)): E.add(tuple(sorted((v[k], v[(k+1) % len(v)]))))
            pieces.append(dict(name=nm, V=V, E=sorted(E), ring=ri, layer=layer))
print('pieces', len(pieces))
# edge directions (mod sign)
dirs = []
for p in pieces:
    for i, j in p['E']:
        u = p['V'][j] - p['V'][i]; u /= np.linalg.norm(u)
        if u[np.argmax(np.abs(u) > 1e-9)] < 0: u = -u
        dirs.append(u)
dirs = np.array(dirs); T = cKDTree(dirs); seen = -np.ones(len(dirs), int); reps = []
for i in range(len(dirs)):
    if seen[i] >= 0: continue
    g = T.query_ball_point(dirs[i], 1e-6); seen[g] = len(reps); reps.append(dirs[i])
reps = np.array(reps); cnt = np.bincount(seen)
print('distinct edge directions in the complex (+/- same):', len(reps))
# angle structure: in the horizontal plane and against vertical (y is vertical)
for k in np.argsort(-cnt):
    u = reps[k]; elev = np.degrees(np.arcsin(abs(u[1]))); az = np.degrees(np.arctan2(u[2], u[0])) % 180
    print(f'   dir {np.round(u,4)}  used {cnt[k]:4d}  elevation {elev:6.2f}  azimuth {az:6.2f}')
# nodes: points where piece corners meet
P = np.vstack([p['V'] for p in pieces]); owner = np.concatenate([[k]*len(p['V']) for k, p in enumerate(pieces)])
TP = cKDTree(P); groups = TP.query_ball_point(P, 1e-6); nodes = {}
for g in groups:
    key = tuple(sorted(g))
    if key not in nodes: nodes[key] = None
nodes = list(nodes)
print('nodes (distinct corner points):', len(nodes))
# per node: the set of edge directions leaving it (union over all pieces at that node)
def node_dirs(g):
    D = []
    for gi in g:
        k = owner[gi]; p = pieces[k]; vi = gi - sum(len(q['V']) for q in pieces[:k]) if False else None
    return D
offs = np.cumsum([0] + [len(p['V']) for p in pieces])
sig = {}
node_info = []
for g in nodes:
    D = []; pcs = set()
    for gi in g:
        k = owner[gi]; vi = gi - offs[k]; p = pieces[k]; pcs.add(k)
        for i, j in p['E']:
            if vi in (i, j):
                o = j if vi == i else i; u = p['V'][o] - p['V'][vi]; D.append(u/np.linalg.norm(u))
    # unique outgoing directions
    U = []
    for u in D:
        if not any(np.linalg.norm(u - w) < 1e-6 for w in U): U.append(u)
    node_info.append(dict(n_pieces=len(pcs), dirs=np.array(U), pos=P[g[0]]))
from collections import Counter
print('pieces per node:', dict(sorted(Counter(n['n_pieces'] for n in node_info).items())))
print('distinct directions leaving a node:', dict(sorted(Counter(len(n['dirs']) for n in node_info).items())))
# node shape classes up to rotation+reflection: invariant = sorted multiset of pairwise angles (good proxy)
def inv(Dm):
    A = sorted(round(float(np.degrees(np.arccos(np.clip(u@v, -1, 1)))), 2) for u, v in itertools.combinations(Dm, 2))
    return (len(Dm), tuple(A))
cls = Counter(inv(n['dirs']) for n in node_info)
print('distinct shared-node shapes (all pieces meeting at a point share one hub):', len(cls))
interior = [n for n in node_info if 0 < n['pos'][1] < 2*L]   # not on the top or bottom face
pickle.dump(dict(reps=reps, cnt=cnt, node_info=node_info), open('lattice.pkl', 'wb'))
