import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial import ConvexHull
COL = ['#c0392b', '#d35400', '#1f618d', '#1e8449', '#e8877b', '#f5b041', '#7fb3d5', '#82e0aa']
def faces(V):
    h = ConvexHull(V); groups = {}
    for s, eq in zip(h.simplices, h.equations):
        k = tuple(np.round(eq, 6)); groups.setdefault(k, set()).update(s)
    out = []
    for k, idx in groups.items():
        P = V[list(idx)]; n = np.array(k[:3]); c = P.mean(0)
        u = P[0] - c; u /= np.linalg.norm(u); w = np.cross(n, u)
        ang = np.arctan2((P - c) @ w, (P - c) @ u); out.append(P[np.argsort(ang)])
    return out
def draw(ax, cells, a, explode=0.18, title=''):
    allV = np.vstack([c['V'] for c in cells]); c0 = allV.mean(0)
    for i, c in enumerate(cells):
        off = (c['V'].mean(0) - c0) * explode
        for F in faces(c['V']):
            ax.add_collection3d(Poly3DCollection([F[:, [0, 2, 1]] + off[[0, 2, 1]]], facecolor=COL[i % 8], edgecolor='k', linewidths=0.4, alpha=0.95))
    lo, hi = allV.min(0) - 1, allV.max(0) + 1
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[2], hi[2]); ax.set_zlim(lo[1], hi[1]); ax.set_box_aspect((hi - lo)[[0, 2, 1]])
    ax.view_init(22, -62); ax.axis('off'); ax.set_title(title, fontsize=9)
