"""Step 3: can a few multi-socket hubs replace all corner joints?
Corner c (3 unit edge vectors) FITS hub h (set of socket directions) if a rotation maps c's 3 edges onto 3 sockets.
Mirror-image prints are different parts, so a hub fits a corner only by rotation; its mirror hub is a separate type.
Candidate hubs: the 24 node shapes of the complex (each is where real corners already meet), and the lattice hub.
Then: minimum set cover (exact, by ILP-free brute force over small subsets)."""
import sys, pickle, numpy as np, itertools, json
sys.path[:0] = ['../../generator', '../generator', '../gen']
from pamtagam_generator import build
exec(open('classify_joints.py').read().split("allc = []")[0])        # corners(), signature()
L = pickle.load(open('lattice.pkl', 'rb'))
TW = dict(ESA='SAM', FLO='LEX', OMO='OSO', WEI='CHI')
# corner types: half A corners + their mirror images (the twins)
corner_list = []
for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
    for c in corners(nm):
        E = np.array(c['edges']); corner_list.append((f"{nm} J{c['idx']+1:02d}", E))
        corner_list.append((f"{TW[nm]} J{c['idx']+1:02d}", E * [-1, 1, 1]))     # mirror twin
def same_shape(A, B):        # rotation only (det +1)
    for p in itertools.permutations(range(3)):
        Bp = B[list(p)]
        if np.allclose(A @ A.T, Bp @ Bp.T, atol=1e-6) and np.sign(np.linalg.det(A)) == np.sign(np.linalg.det(Bp)): return True
    return False
types = []
for n, E in corner_list:
    for t in types:
        if same_shape(t['E'], E): t['members'].append(n); break
    else: types.append(dict(E=E, members=[n]))
print('corner joint types (rotation only, twins included):', len(types), ' corners:', len(corner_list))
def fits(E, D, tol=1e-5):
    G = E @ E.T; dE = np.linalg.det(E)
    Dn = D
    # candidate socket triples whose pairwise angles match
    for i in range(len(Dn)):
        if True:
            for j in range(len(Dn)):
                if j == i or abs(Dn[i] @ Dn[j] - G[0, 1]) > tol: continue
                for k in range(len(Dn)):
                    if k in (i, j) or abs(Dn[i] @ Dn[k] - G[0, 2]) > tol or abs(Dn[j] @ Dn[k] - G[1, 2]) > tol: continue
                    if np.sign(np.linalg.det(Dn[[i, j, k]])) == np.sign(dE): return True
    return False
hubs = []
seenk = []
for n in L['node_info']:
    D = n['dirs']; key = tuple(sorted(round(float(np.degrees(np.arccos(np.clip(u @ v, -1, 1)))), 2) for u, v in itertools.combinations(D, 2)))
    det_sig = tuple(sorted(round(float(np.linalg.det(D[[i, j, k]])), 4) for i, j, k in itertools.combinations(range(len(D)), 3)))
    if (len(D), key, det_sig) in seenk: continue
    seenk.append((len(D), key, det_sig)); hubs.append(dict(name=f"node{len(hubs)+1}-{len(D)}s", D=D, npieces=n['n_pieces']))
lat = L['reps'][np.argsort(-L['cnt'])[:13]]; latD = np.r_[lat, -lat]
hubs.append(dict(name='lattice-26s', D=latD, npieces=None))
print('candidate hubs (node shapes, chirality kept):', len(hubs) - 1, '+ lattice hub')
F = np.array([[fits(t['E'], h['D']) for h in hubs] for t in types])
print('corner types covered by the lattice hub alone:', F[:, -1].sum(), 'of', len(types), '=', sum(len(t['members']) for t, f in zip(types, F[:, -1]) if f), 'of', len(corner_list), 'corners')
print('corner types that fit no candidate hub:', [types[i]['members'] for i in np.where(~F.any(1))[0]])
# exact minimum set cover as an integer program (scipy milp)
from scipy.optimize import milp, LinearConstraint, Bounds
def min_cover(F, cost=None):
    nh = F.shape[1]; c = np.ones(nh) if cost is None else cost
    r = milp(c, constraints=LinearConstraint(F.astype(float), lb=1, ub=np.inf), integrality=np.ones(nh), bounds=Bounds(0, 1))
    return tuple(np.where(r.x > 0.5)[0])
best = min_cover(F)
print('minimum number of hub types covering every corner of the pod (and so the complex):', len(best))
for h in best:
    cov = [types[i] for i in np.where(F[:, h])[0]]
    print(f"   {hubs[h]['name']:14s} sockets {len(hubs[h]['D']):2d}  covers {len(cov):2d} corner types / {sum(len(t['members']) for t in cov):2d} corners")
json.dump(dict(types=[t['members'] for t in types], hubs=[dict(name=h['name'], sockets=np.round(h['D'], 6).tolist()) for h in hubs],
               fits=F.tolist(), best=[hubs[h]['name'] for h in best]), open('hub_cover.json', 'w'), indent=1)
pickle.dump(dict(types=types, hubs=hubs, F=F, best=best), open('hub_cover.pkl', 'wb'))
