import sys, itertools, numpy as np
from l14_generator import build
def corner_edges(V, F):
    out = []
    for i in range(len(V)):
        nb = set()
        for f in F:
            v = f['v']
            if i in v: k = v.index(i); nb |= {v[k-1], v[(k+1) % len(v)]}
        out.append(np.array([(V[j]-V[i])/np.linalg.norm(V[j]-V[i]) for j in sorted(nb)]))
    return out
def key(E):
    n = len(E); best = None
    for p in itertools.permutations(range(n)):
        Ep = E[list(p)]
        if n == 3 and np.linalg.det(Ep) < 0: continue
        k = (n,) + tuple(np.round((Ep @ Ep.T)[np.triu_indices(n, 1)], 5)); best = k if best is None or k < best else best
    return best
def types(M):
    ks = {}; n = 0
    for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
        s = M['rect'][nm][0]
        for i, E in enumerate(corner_edges(s['V'], s['F'])):
            for m, tag in ((1, nm), (-1, M['TWIN'][nm])):
                ks.setdefault(key(E * [m, 1, 1]), []).append(f'{tag}@{i+1}'); n += 1
    return ks, n
if __name__ == '__main__':
    M = build(); ks, n = types(M); print('L14 default: joint types', len(ks), 'corners', n)
    b = M['params']['b']
    for f in (0.40, 0.45, 0.50, 0.5714, 0.60, 0.65, 0.70):
        Mz = build(zc=f * b); k2, _ = types(Mz); print(f'   zc = {f:.4f} b -> {len(k2)} joint types, ESA {Mz["rect"]["ESA"][0]["vol"]:.1f} FLO {Mz["rect"]["FLO"][0]["vol"]:.1f}')
