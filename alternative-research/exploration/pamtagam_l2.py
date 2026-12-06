import numpy as np, pickle, itertools, time
from multiprocessing import Pool
from pamtagam_l import *
Hb = pieces(P0)
# anchors: corners of the half block, edge midpoints, face centres, centre, and PAMTAGAM's own corner points
V0 = np.vstack([m['V'] for m in Hb.values()]); V0 = np.unique(np.round(V0, 9), axis=0)
box = np.array([[x, y, z] for x in (0, a) for y in (0, L) for z in (0, b)]); box = box[box[:, 0] / a + box[:, 2] / b >= 1 - 1e-9]
anch = list(box) + [(p + q) / 2 for p, q in itertools.combinations(box, 2)] + list(V0) + [box.mean(0)]
anch = np.unique(np.round(np.array(anch), 9), axis=0)
N4 = [s * n for n in normals for s in (1, -1) if s * n @ P0['P4'][0] > 0.3 and abs(n[0]) < 1e-9]   # P4 keeps running the full depth (contains x)
N7 = [s * n for n in normals for s in (1, -1) if s * n @ P0['P7'][0] > 0.3]
hs_ = [round(P0['P6'][1], 6), round(b / 2, 6), round(b * 0.4, 6)]
_unused = sorted({round(P0['P6'][1], 6), round(b / 2, 6), round(b / 3, 6), round(2 * b / 5, 6)} | {round(p[2], 6) for p in anch if 0.15 * b < p[2] < 0.85 * b})
print('anchors', len(anch), 'P4 normals', len(N4), 'P7 normals', len(N7), 'P6 positions', len(hs_))
def job(args):
    n4, n7 = args; out = []
    d4s = sorted({round(float(n4 @ p), 6) for p in anch}); d7s = sorted({round(float(n7 @ p), 6) for p in anch})
    for h in hs_:
        for d4 in d4s:
            for d7 in d7s:
                P = planes(n4, d4, n7, d7, h); pc = pieces(P)
                if pc is None: continue
                vols = {k: v['vol'] for k, v in pc.items()}
                if min(vols.values()) < 0.10 * 187.635 or abs(sum(vols.values()) - 187.635) > 1e-3: continue
                if any(len(v['V']) < 4 for v in pc.values()): continue
                ks, nc = joint_types(pc)
                dv = max(abs(vols[k] - ref[k]['vol']) / ref[k]['vol'] for k in vols)
                out.append((len(ks), dv, h, d4, d7, n4, n7, vols))
    return out
if __name__ == '__main__':
    t = time.time()
    with Pool(4) as Pp: R = Pp.map(job, list(itertools.product(N4, N7)))
    R = [r for rr in R for r in rr]; print('designs', len(R), '%.0f s' % (time.time() - t))
    pickle.dump(R, open('pamtagam_l2.pkl', 'wb'))
    # Pareto front: fewest types for a given shape change
    R.sort(key=lambda r: (r[0], r[1])); front = []; bestdv = 9
    for r in R:
        if r[1] < bestdv - 1e-9: front.append(r); bestdv = r[1]
    for r in front[:14]:
        print(f"types {r[0]:2d} | worst volume change {100*r[1]:5.1f}% | vols " + ', '.join(f"{k} {v:.1f}" for k, v in r[7].items()))
