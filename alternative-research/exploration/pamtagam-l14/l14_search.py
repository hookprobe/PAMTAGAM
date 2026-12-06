"""Search the two free L14 cuts (Q splits ESA/FLO, R splits OMO/WEI) over vertical lattice planes through lattice
anchor points. Goal: 0 T-junctions in the ring (contact faces line up 1:1), then fewest joint types, then balance."""
import numpy as np, itertools, pickle, time, sys
from multiprocessing import Pool
sys.path[:0] = ['../../../generator', '../gen', '../generator']
import pamtagam_generator as G
from l14_joints import types
from l14_tj import tj_count
D = G.DEFAULT; a, L, b, t5 = D['a'], D['L'], D['b'], D['theta5']
base = {}
c = np.array([a/2, L/2, b/2])
base['x0'] = (np.array([-1., 0, 0]), 0.); base['xa'] = (np.array([1., 0, 0]), a)
base['y0'] = (np.array([0, -1., 0]), 0.); base['yL'] = (np.array([0, 1., 0]), L)
base['z0'] = (np.array([0, 0, -1.]), 0.); base['zb'] = (np.array([0, 0, 1.]), b)
n2 = np.array([1/a, 0, 1/b]); base['P2'] = (n2/np.linalg.norm(n2), 1/np.linalg.norm(n2))
tt = np.radians(t5); n5 = np.array([-np.sin(tt), np.cos(tt), 0]); base['P5'] = (n5, n5 @ c)
dirs = [np.array([np.cos(np.radians(t)), 0, np.sin(np.radians(t))]) for t in range(0, 180, 30)]   # vertical plane normals
# anchors: half-block corners, edge midpoints, centre lines (x,z only matters for vertical planes)
xz = [(0, b), (a, 0), (a, b)]; xz += [((p[0]+q[0])/2, (p[1]+q[1])/2) for p, q in itertools.combinations(xz[:3], 2)]
xz += [(sum(p[0] for p in xz[:3])/3, sum(p[1] for p in xz[:3])/3), (a/2, b/2), (0, 0)]
xz += [(a, b/2), (a, b/3), (a, 2*b/3), (a/2, b), (2*a/3, b), (a/3, b)]
def model(nq, dq, nr, dr):
    P = dict(base); P['Q'] = (nq, dq); P['R'] = (nr, dr); neg = lambda k: (-P[k][0], -P[k][1])
    box = [P[k] for k in ('x0', 'xa', 'y0', 'yL', 'z0', 'zb')]; H = box + [neg('P2')]
    cells = {'ESA': H + [P['P5'], neg('Q')], 'FLO': H + [P['P5'], P['Q']], 'OMO': H + [neg('P5'), P['R']], 'WEI': H + [neg('P5'), neg('R')]}
    rect = {}
    for nm, HS in cells.items():
        V, F = G._cell(HS)
        if len(V) < 4: return None
        vol = G._vol(V, F)
        if vol < 0.10 * 187.635: return None
        rect[nm] = [dict(V=V, F=F, vol=vol, parts=[V])]
    TW = dict(ESA='SAM', FLO='LEX', OMO='OSO', WEI='CHI')
    return dict(params=dict(a=a, L=L, b=b), planes=P, rect=rect, TWIN=TW)
def ring_of(M):
    nA, oA = np.array([1., 0, 0]), a; P = M['planes']; nn2 = np.array(P['P2'][0]); o2 = P['P2'][1]
    Rf = lambda X, n, o: X - 2*np.outer(X @ n - o, n); out = []
    for k in range(6):
        for mir in (False, True):
            for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
                V = M['rect'][nm][0]['V'].copy()
                if mir: V = Rf(V, nA, oA)
                for _ in range(k): V = Rf(Rf(V, nA, oA), nn2, o2)
                out.append(dict(name=nm, V=V, F=M['rect'][nm][0]['F']))
    return out
opts = []
for d in dirs:
    for p in xz:
        o = round(float(d[0]*p[0] + d[2]*p[1]), 9)
        if not any(np.allclose(d, q[0]) and abs(o - q[1]) < 1e-9 for q in opts): opts.append((d, o))
def job(i):
    nq, dq = opts[i]; out = []
    for nr, dr in opts:
        for sq, sr in itertools.product((1, -1), (1, -1)):
            M = model(sq*nq, sq*dq, sr*nr, sr*dr)
            if M is None: continue
            tj = tj_count(ring_of(M)) // 4
            if tj > 24: continue
            ks, _ = types(M)
            vols = {k: v[0]['vol'] for k, v in M['rect'].items()}
            out.append((tj, len(ks), max(vols.values())/min(vols.values()), (sq*nq, sq*dq, sr*nr, sr*dr), vols))
    return out
if __name__ == '__main__':
    print('vertical lattice plane options', len(opts)); t = time.time()
    with Pool(4) as Pp: R = [r for rr in Pp.map(job, range(len(opts))) for r in rr]
    print('valid designs with few T-junctions', len(R), '%.0f s' % (time.time() - t))
    pickle.dump(dict(R=R, opts=opts), open('l14_search.pkl', 'wb'))
    R.sort(key=lambda r: (r[0], r[1], r[2]))
    for r in R[:15]:
        nq, dq, nr, dr = r[3]
        print(f"T-junctions {r[0]:3d} | joint types {r[1]:2d} | biggest/smallest piece {r[2]:.2f} | Q normal {np.round(nq,3)} off {dq:.3f} | R normal {np.round(nr,3)} off {dr:.3f} | " + ', '.join(f'{k} {v:.1f}' for k, v in r[4].items()))
