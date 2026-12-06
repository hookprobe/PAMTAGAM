import pickle, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial import ConvexHull
from l14_generator import build
D = pickle.load(open('l14_growth.pkl', 'rb')); M = D['M']; a, L, b = [M['params'][k] for k in 'aLb']
COL = dict(ESA='#c0392b', SAM='#e8877b', FLO='#d35400', LEX='#f5b041', OMO='#1f618d', OSO='#7fb3d5', WEI='#1e8449', CHI='#82e0aa')
LT = np.array([0.35, 0.8, 0.5]); LT /= np.linalg.norm(LT)
def faces(V):
    h = ConvexHull(V); g = {}
    for s, eq in zip(h.simplices, h.equations): g.setdefault(tuple(np.round(eq, 6)), set()).update(s)
    out = []
    for k, idx in g.items():
        P = V[list(idx)]; n = np.array(k[:3]); c = P.mean(0); u = P[0] - c; u /= np.linalg.norm(u); w = np.cross(n, u)
        out.append((P[np.argsort(np.arctan2((P - c) @ w, (P - c) @ u))], n))
    return out
def draw(ax, items, explode=0.0, view=(20, -55), title='', lw=0.4):
    allV = np.vstack([V for _, V in items]); c0 = allV.mean(0)
    for nm, V in items:
        off = (V.mean(0) - c0) * explode
        for F, n in faces(V):
            sh = 0.55 + 0.45 * max(0, n @ LT); col = np.array(matplotlib.colors.to_rgb(COL[nm])) * sh
            ax.add_collection3d(Poly3DCollection([(F + off)[:, [0, 2, 1]]], facecolor=np.clip(col, 0, 1), edgecolor='k', linewidths=lw))
    lo, hi = allV.min(0) - 0.5, allV.max(0) + 0.5; s = (hi - lo) * (1 + explode)
    m = (lo + hi) / 2; lo, hi = m - s / 2, m + s / 2
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[2], hi[2]); ax.set_zlim(lo[1], hi[1]); ax.set_box_aspect((hi - lo)[[0, 2, 1]])
    ax.view_init(*view); ax.axis('off'); ax.set_title(title, fontsize=10)
fig = plt.figure(figsize=(18, 11), dpi=110)
half = [(nm, M['rect'][nm][0]['V']) for nm in ('ESA', 'FLO', 'OMO', 'WEI')]
draw(fig.add_subplot(2, 3, 1, projection='3d'), half, explode=0.35, title='L14 half pod: 4 pieces (convex, 5–6 faces)\nESA 66.8 · FLO 36.1 · OMO 46.9 · WEI 37.8 m³')
for i, (pod, t) in enumerate((('rect', 'Rectangular pod (block)'), ('tri', 'Triangular pod'), ('toy', 'House pod'))):
    draw(fig.add_subplot(2, 3, 2 + i, projection='3d'), [(nm, s[0]['V']) for nm, s in M[pod].items()], explode=0.12, title=t + ' — 8 pieces, 0 overlap')
draw(fig.add_subplot(2, 3, 5, projection='3d'), [(p['name'], p['V']) for p in D['ring']], view=(60, -60), title='Ring: 48 pieces = hexagonal prism, 0 overlap', lw=0.2)
draw(fig.add_subplot(2, 3, 6, projection='3d'), [(p['name'], p['V']) for p in D['cx']], view=(30, -50), title='Complex: 7 rings × 2 layers = 672 pieces, 0 overlap\n24 white houses (ESA/SAM ×4, convex)', lw=0.1)
fig.suptitle('PAMTAGAM-L14: the same block, re-cut along the honeycomb lattice — 14 joint types (PAMTAGAM today: 40)', fontsize=13)
plt.tight_layout(); plt.savefig('l14_overview.png')
