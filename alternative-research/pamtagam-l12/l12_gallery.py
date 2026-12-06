import pickle, numpy as np, sys
from l12_render import draw, plt
def patch_of(which):
    TW = {'ESA': 'SAM', 'SAM': 'ESA', 'FLO': 'LEX', 'LEX': 'FLO', 'OMO': 'OSO', 'OSO': 'OMO', 'WEI': 'CHI', 'CHI': 'WEI'}
    if which == 'pamtagam':
        d = pickle.load(open(next(p for p in ('../../generator/rings_base.pkl', '../generator/rings_base.pkl', '../gen/rings_base.pkl') if __import__('os').path.exists(p)), 'rb')); ring = [dict(name=p['name'], V=p['V']) for p in d['R1']]; L, b = d['L'], d['b']
    else:
        D = pickle.load(open(f'{which}_growth.pkl', 'rb')); ring = D['ring']; L, b = D['M']['params']['L'], D['M']['params']['b']
    out = []
    for t in (np.zeros(3), np.array([0, 0, 2 * b])):
        for layer in (0, 1):
            for p in ring:
                V = p['V'] + t; nm = p['name']
                if layer: V = V * [1, -1, 1] + [0, 2 * L, 0]; nm = TW[nm]
                out.append(dict(name=nm, V=V))
    return out
H = patch_of('pamtagam'); Lp = patch_of('l12')
fh = pickle.load(open('compounds_pamtagam.pkl', 'rb')); fl = pickle.load(open('compounds_l12.pkl', 'rb'))
wh = [k for k in fh if k[0] == ('ESA', 'ESA', 'SAM', 'SAM')][0]
picks = [('PAMTAGAM reference: white house', H, fh[wh][0], wh)]
want = [(('ESA', 'FLO', 'LEX', 'SAM'), 5), (('CHI', 'ESA', 'SAM', 'WEI'), 5), (('FLO', 'LEX', 'OMO', 'OSO'), 5), (('CHI', 'LEX', 'OSO', 'SAM'), 5), (('ESA', 'FLO', 'SAM'), 7), (('ESA', 'SAM'), 7), (('OMO', 'OMO', 'OSO', 'OSO'), 8)]
for names, nf in want:
    ks = [k for k in fl if k[0] == names and k[2] == nf]
    if ks: picks.append((f"L12: {'+'.join(names)}", Lp, fl[ks[0]][0], ks[0]))
fig = plt.figure(figsize=(18, 9), dpi=110)
for i, (t, P, idx, k) in enumerate(picks[:8]):
    ax = fig.add_subplot(2, 4, i + 1, projection='3d')
    draw(ax, [(P[j]['name'], P[j]['V']) for j in idx], explode=0.0, hide=False, title=f"{t}\n{k[1]:.1f} m³, one convex solid with {k[2]} faces, {len(fl.get(k, fh.get(k)))}× in 2 rings")
fig.suptitle('Shape investigation: groups of pieces that form one convex solid in the grown structure (L12: 41 kinds, 722 occurrences; PAMTAGAM: 21 kinds, 316)', fontsize=12)
plt.tight_layout(); plt.savefig('l12_compounds.png')
