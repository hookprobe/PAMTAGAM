"""Clean renders: only the outside faces of an assembly are drawn (faces pressed against a neighbour are hidden)."""
import pickle, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from scipy.spatial import ConvexHull
COL = dict(ESA='#c0392b', SAM='#e8877b', FLO='#d35400', LEX='#f5b041', OMO='#1f618d', OSO='#7fb3d5', WEI='#1e8449', CHI='#82e0aa')
LT = np.array([0.35, 0.8, 0.5]); LT /= np.linalg.norm(LT)
def faces(V):
    h = ConvexHull(V); g = {}
    for s, eq in zip(h.simplices, h.equations): g.setdefault(tuple(np.round(eq, 7)), set()).update(s)
    out = []
    for k, idx in g.items():
        P = V[list(idx)]; n = np.array(k[:3]); c = P.mean(0); u = P[0] - c; u /= np.linalg.norm(u); w = np.cross(n, u)
        out.append((P[np.argsort(np.arctan2((P - c) @ w, (P - c) @ u))], n))
    return out
def outside_faces(items):
    H = [ConvexHull(V).equations for _, V in items]; C = [V.mean(0) for _, V in items]; out = []
    for i, (nm, V) in enumerate(items):
        for F, n in faces(V):
            q = F.mean(0) + n * 1e-3; hidden = False
            for j, eq in enumerate(H):
                if j != i and np.linalg.norm(C[j] - q) < 15 and np.all(eq[:, :3] @ q + eq[:, 3] < 1e-9): hidden = True; break
            if not hidden: out.append((nm, F, n))
    return out
def draw(ax, items, explode=0.0, view=(22, -55), title='', lw=0.5, hide=True):
    allV = np.vstack([V for _, V in items]); c0 = allV.mean(0)
    if explode or not hide: fl = [(nm, F, n, (V.mean(0) - c0) * explode) for nm, V in items for F, n in faces(V)]
    else: fl = [(nm, F, n, 0) for nm, F, n in outside_faces(items)]
    for nm, F, n, off in fl:
        sh = 0.5 + 0.5 * max(0, n @ LT); col = np.clip(np.array(matplotlib.colors.to_rgb(COL[nm])) * sh, 0, 1)
        ax.add_collection3d(Poly3DCollection([(F + off)[:, [0, 2, 1]]], facecolor=col, edgecolor='#222', linewidths=lw))
    lo, hi = allV.min(0), allV.max(0); s = (hi - lo) * (1 + explode) + 0.5; m = (lo + hi) / 2; lo, hi = m - s / 2, m + s / 2
    ax.set_xlim(lo[0], hi[0]); ax.set_ylim(lo[2], hi[2]); ax.set_zlim(lo[1], hi[1]); ax.set_box_aspect((hi - lo)[[0, 2, 1]])
    ax.view_init(*view); ax.axis('off'); ax.set_title(title, fontsize=10)
if __name__ == '__main__':
    D = pickle.load(open('l12_growth.pkl', 'rb')); M = D['M']
    fig = plt.figure(figsize=(18, 11), dpi=110)
    draw(fig.add_subplot(2, 3, 1, projection='3d'), [(nm, M['rect'][nm][0]['V']) for nm in ('ESA', 'FLO', 'OMO', 'WEI')], explode=0.35,
         title='L12 half pod: 4 wedges (5 faces, 6 corners each)\nESA 56.0 · FLO 46.9 · OMO 46.9 · WEI 37.8 m³')
    for i, (pod, t) in enumerate((('rect', 'Rectangular pod (block)'), ('tri', 'Triangular pod'), ('toy', 'House pod'))):
        draw(fig.add_subplot(2, 3, 2 + i, projection='3d'), [(nm, s[0]['V']) for nm, s in M[pod].items()], explode=0.15, title=t + ': 8 pieces, 0 overlap')
    draw(fig.add_subplot(2, 3, 5, projection='3d'), [(p['name'], p['V']) for p in D['ring']], view=(55, -60), title='Ring: 48 pieces, hexagonal prism\n0 overlap, 0 mismatched edges')
    draw(fig.add_subplot(2, 3, 6, projection='3d'), [(p['name'], p['V']) for p in D['cx']], view=(30, -50), lw=0.25, title='Complex: 7 rings × 2 layers = 672 pieces\n0 overlap, 0 mismatched edges, 515 joint points')
    fig.suptitle('PAMTAGAM-L12: the PAMTAGAM block re-cut along the honeycomb lattice — 12 joint types (PAMTAGAM: 40)', fontsize=13)
    plt.tight_layout(); plt.savefig('l12_overview.png')
