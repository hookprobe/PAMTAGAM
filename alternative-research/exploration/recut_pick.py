import pickle, numpy as np, json
from recut_search import *
from recut_render import draw, plt
R = pickle.load(open('recut_results.pkl', 'rb'))['allr']
def build(pls):
    A, B, C = pls
    def sp(hss, pl):
        n, d = pl; return cell(hss + [np.r_[n, -d]]), cell(hss + [np.r_[-n, d]])
    h1, h2 = sp(H, A); c = list(sp(list(h1['hs']), B)) + list(sp(list(h2['hs']), C)); return c
def shapes(cells):
    sig = set()
    for c in cells:
        for m in (False, True):
            V = c['V'] * ([-1, 1, 1] if m else 1)
            D = np.sort(np.round([np.linalg.norm(p - q) for i, p in enumerate(V) for q in V[i+1:]], 4))
            sig.add((len(V), tuple(D)))
    return sig
picks = {}
for s in (0, 1, 2, 3):
    c = [r for r in R if r[1] >= s]; m = min(r[0] for r in c); c = [r for r in c if r[0] == m]
    best = max(c, key=lambda r: (min(r[2]), -np.std(r[2])))      # most balanced volumes
    cells = build(best[3]); ks, n = joint_types(cells)
    # piece types: twins are mirrors; count distinct shapes among the 8 pieces
    picks[s] = dict(types=len(ks), slanted=best[1], vols=[round(v, 2) for v in best[2]], cells=cells, planes=best[3])
    print(f'tier >= {s} slanted: {len(ks)} joint types | volumes {best[2]} m3 (PAMTAGAM: 33.3 / 39.0 / 45.8 / 69.6)')
pickle.dump(picks, open('recut_picks.pkl', 'wb'))
fig = plt.figure(figsize=(16, 5.2), dpi=120)
names = {0: 'only vertical + horizontal cuts', 1: '1 slanted cut', 2: '2 slanted cuts', 3: '3 slanted cuts (like PAMTAGAM)'}
for i, s in enumerate((0, 1, 2, 3)):
    ax = fig.add_subplot(1, 4, i + 1, projection='3d'); p = picks[s]
    draw(ax, p['cells'], a, title=f"{names[s]}\n{p['types']} joint types (PAMTAGAM today: 40)\nvolumes {', '.join(f'{v:.0f}' for v in p['vols'])} m³")
fig.suptitle('Half pod re-cut along the honeycomb lattice: best design per number of slanted cuts (twins = mirror)', fontsize=11)
plt.tight_layout(); plt.savefig('recut_candidates.png')
