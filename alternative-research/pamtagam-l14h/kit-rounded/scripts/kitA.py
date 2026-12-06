"""PAMTAGAM-L14H 1:30 kit A: rounded edges (r = 10 mm = 300 mm at 1:1).
Each piece is a rounded shell (2 mm skin) cut into
  caps   - one per corner, holding the 3 stick ends (14 types, like the joints),
  rails  - one per edge: the rounded edge with a tube for the 3 mm stick and a ledge each side for the panels,
  panels - one per face: a flat 2 mm plate that sits on the rail ledges,
  sticks - 3 mm, one per edge, through the rail tube into both caps.
Geometry in the generator frame (y up), mm at 1:30.  Usage: python3 kitA.py out.json [--check]"""
import sys, os, json, itertools, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../..'), os.path.join(HERE, '../../l14'), os.path.join(HERE, '../../gen')]
from l14h_generator import build
import manifold3d as m3d
from scipy.spatial import HalfspaceIntersection
K = dict(scale=30, r=10.0, t=2.0, tube=5.6, ks=3.8, bore=3.2, stick=3.0, depth=6.0, gap=0.15, ledge_w=3.0, ledge_t=1.2, ledge_gap=0.1, wall=1.0)
SC = 1000.0 / K['scale']; PIECES = ('ESA', 'FLO', 'OMO', 'WEI')
unit = lambda v: v / np.linalg.norm(v)

def piece(nm, M):
    s = M['rect'][nm][0]; V = s['V'] * SC; F = s['F']; c = V.mean(0)
    faces = []
    for f in F:
        P = V[f['v']]; n = unit(np.cross(P[1] - P[0], P[2] - P[0]))
        if n @ (P[0] - c) < 0: n = -n
        faces.append(dict(v=list(f['v']), n=n, o=float(n @ P[0]), lab=f['plane'].rstrip("'")))
    E = {}
    for fi, f in enumerate(faces):
        v = f['v']
        for k in range(len(v)): E.setdefault(tuple(sorted((v[k], v[(k + 1) % len(v)]))), []).append(fi)
    r, t = K['r'], K['t']; edges = {}
    for e, (fa, fb) in E.items():
        A, B = V[e[0]], V[e[1]]; u = unit(B - A); Le = np.linalg.norm(B - A)
        na, nb = faces[fa]['n'], faces[fb]['n']; alpha = np.pi - np.arccos(np.clip(na @ nb, -1, 1))   # interior dihedral
        bis = -unit(na + nb); d = r / np.sin(alpha / 2); C = A + bis * d                              # fillet axis through C
        ax = C - bis * (r - K['ks'])                                                                  # stick axis, ks below the round
        s = r / np.tan(alpha / 2); w = {}
        for fi in (fa, fb):
            wf = unit(np.cross(faces[fi]['n'], u)); ctr = V[faces[fi]['v']].mean(0)
            if wf @ (ctr - A) < 0: wf = -wf
            w[fi] = wf
        edges[e] = dict(u=u, L=Le, A=A, faces=(fa, fb), alpha=alpha, bis=bis, C=C, ax=ax, s=s, w=w)
    # ball centre per corner = vertex of the inner polytope (faces moved in by r)
    ball = {}
    for i in range(len(V)):
        fs = [fi for fi, f in enumerate(faces) if i in f['v']]
        Nm = np.array([faces[fi]['n'] for fi in fs]); ball[i] = np.linalg.lstsq(Nm, np.array([faces[fi]['o'] - r for fi in fs]), rcond=None)[0]
    return dict(V=V, faces=faces, edges=edges, ball=ball)

def depth_in(P, x):
    """depth of x below the rounded surface (positive inside): r - distance to the inner polytope (convex)."""
    inner = [(f['n'], f['o'] - K['r']) for f in P['faces']]
    viol = [n @ x - o for n, o in inner]
    if max(viol) <= 0: return K['r'] + min(-v for v in viol)
    # distance to polytope: project iteratively onto violated planes (small problem; use QP via lstsq on active set)
    from scipy.optimize import minimize
    cons = [{'type': 'ineq', 'fun': (lambda y, n=n, o=o: o - n @ y)} for n, o in inner]
    y0 = np.mean([P['ball'][i] for i in P['ball']], 0)
    res = minimize(lambda y: np.sum((y - x) ** 2), y0, constraints=cons, method='SLSQP', options=dict(ftol=1e-12, maxiter=200))
    return K['r'] - np.sqrt(res.fun)

def corner_lengths(P):
    """Lc[(vertex, edge)]: how far the cap reaches along each edge from its corner."""
    V, faces, edges = P['V'], P['faces'], P['edges']; Lc = {}; ext = K['ledge_w'] + 0.5
    for i in range(len(V)):
        inc = [e for e in edges if i in e]
        dirs = {e: (edges[e]['u'] if e[0] == i else -edges[e]['u']) for e in inc}
        for e in inc:
            E_ = edges[e]; need = [12.0]
            # 1) the strips (rail + ledge) of two edges meeting at this corner must overlap only inside the cap
            for fi in E_['faces']:
                e2 = [x for x in inc if x != e and fi in edges[x]['faces']][0]; E2 = edges[e2]
                n = faces[fi]['n']
                for d1, d2 in itertools.product((E_['s'], E_['s'] + ext), (E2['s'], E2['s'] + ext)):
                    Mx = np.array([E_['w'][fi], E2['w'][fi], n]); q = np.linalg.solve(Mx, [E_['w'][fi] @ V[i] + d1, E2['w'][fi] @ V[i] + d2, n @ V[i]])
                    need.append((q - V[i]) @ dirs[e] + 1.0)
            # 2) the ball (rolling-ball corner) stays in the cap
            need.append((P['ball'][i] - V[i]) @ dirs[e] + 2.0)
            # 3) the bore end (depth mm in from the cap face) keeps 'wall' mm of material round it
            base = E_['ax'] + (V[i] - E_['A'])                      # axis point level with this corner
            for p in np.arange(0, 80, 0.5):
                x = base + dirs[e] * p
                if depth_in(P, x) >= K['bore'] / 2 + K['wall']: break
            need.append(p + K['depth'])
            Lc[(i, e)] = float(max(need))
    return Lc

# ------------------------------------------------------------------ manifold oracle
def hs_poly(hs, box):
    """manifold of {x : n.x <= o for (n, o) in hs} inside box (lo, hi)."""
    lo, hi = box; m = m3d.Manifold.cube(list(map(float, hi - lo))).translate(list(map(float, lo)))
    for n, o in hs:
        l = np.linalg.norm(n); m = m.trim_by_plane(list(map(float, -n / l)), float(-o / l))
    return m
def cyl(a, u, h, dia):
    u = unit(u); z = np.array([0, 0, 1.]); v = np.cross(z, u); s = np.linalg.norm(v); c = z @ u
    R = (np.eye(3) if c > 0 else np.diag([1., -1., -1.])) if s < 1e-12 else (np.eye(3) + (vx := np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])) + vx @ vx * ((1 - c) / s ** 2))
    m = m3d.Manifold.cylinder(float(h), float(dia / 2), float(dia / 2), 64)
    T = np.c_[R, a]; return m.transform(T.tolist())
def spheres_hull(cs, rad):
    S = m3d.Manifold.sphere(float(rad), 64); pts = []
    for c in cs: pts += (np.array(S.to_mesh().vert_properties)[:, :3] + c).tolist()
    return m3d.Manifold.hull_points(pts)

def parts(nm, M, oracle=False):
    P = piece(nm, M); Lc = corner_lengths(P); V, faces, edges = P['V'], P['faces'], P['edges']
    r, t, g = K['r'], K['t'], K['gap']; lo, hi = V.min(0) - 30, V.max(0) + 30
    Z = dict(cap={}, capg={}, rail={}, panel={}, ledge={}, stick={}, tube={})
    for i in range(len(V)):
        inc = [e for e in edges if i in e]
        dirs = {e: (edges[e]['u'] if e[0] == i else -edges[e]['u']) for e in inc}
        Z['cap'][i] = [(dirs[e], dirs[e] @ V[i] + Lc[(i, e)]) for e in inc]
        Z['capg'][i] = [(dirs[e], dirs[e] @ V[i] + Lc[(i, e)] + g) for e in inc]
    for e, E_ in edges.items():
        u, A = E_['u'], E_['A']; L0, L1 = Lc[(e[0], e)], Lc[(e[1], e)]
        assert E_['L'] - L0 - L1 > 20, (nm, e, E_['L'], L0, L1)
        ext = K['ledge_w'] + 0.5
        Z['rail'][e] = [(-u, -(u @ A + L0 + g)), (u, u @ A + E_['L'] - L1 - g)] + [(E_['w'][fi], E_['w'][fi] @ A + E_['s'] + ext) for fi in E_['faces']]
        Z['tube'][e] = (E_['ax'] - u * 5, u, E_['L'] + 10)
        Z['stick'][e] = (E_['ax'] + u * (L0 - K['depth']), u, E_['L'] - L0 - L1 + 2 * K['depth'])
        for fi in E_['faces']:
            n, w, s = faces[fi]['n'], E_['w'][fi], E_['s']; p0 = A + u * (L0 + g); p1 = A + u * (E_['L'] - L1 - g)
            top = faces[fi]['o']
            # ledge A bridges to the skin (to the panel gap); ledge B runs under the panel edge
            def prism(y0, y1, z0, z1):
                pts = []
                for p in (p0, p1):
                    for y in (y0, y1):
                        for z in (z0, z1):
                            q = p + w * y; q = q + n * (top - z - n @ q); pts.append(q)
                return np.array(pts)
            Z['ledge'][(e, fi)] = [prism(s - 1.0, s + 0.05, t - 0.05, t + K['ledge_t'] + K['ledge_gap']),
                                   prism(s - 0.05, s + K['ledge_w'], t + K['ledge_gap'], t + K['ledge_t'] + K['ledge_gap'])]
    for fi, f in enumerate(faces):
        hs = [(f['n'] * -1, -(f['o'] - t - 0.05))]
        for e, E_ in edges.items():
            if fi in E_['faces']: hs.append((-E_['w'][fi], -(E_['w'][fi] @ E_['A'] + E_['s'] + g)))
        Z['panel'][fi] = hs
        Z['panel_core'] = Z.get('panel_core', {}); Z['panel_core'][fi] = [(f['n'] * -1, -(f['o'] - t - 0.05))] + \
            [(-E_['w'][fi], -(E_['w'][fi] @ E_['A'] + E_['s'])) for e, E_ in edges.items() if fi in E_['faces']]
    out = dict(P=P, Lc=Lc, Z=Z, box=(lo, hi))
    if oracle:
        RP = spheres_hull([P['ball'][i] for i in P['ball']], r); core = spheres_hull([P['ball'][i] for i in P['ball']], r - t)
        Fm = RP - core
        for e, (a, u, h) in Z['tube'].items(): Fm = Fm + cyl(a, u, h, K['tube'])
        for k, prs in Z['ledge'].items():
            for pr in prs: Fm = Fm + m3d.Manifold.hull_points(pr.tolist())
        Fm = Fm ^ RP
        vol = {}; bod = {}
        for i, hs in Z['cap'].items():
            m = hs_poly(hs, out['box']) ^ Fm
            for e in edges:
                if i in e:
                    E_ = edges[e]; d = E_['u'] if e[0] == i else -E_['u']; base = E_['ax'] + (V[i] - E_['A'])
                    m = m - cyl(base + d * (Lc[(i, e)] - K['depth']), d, K['depth'] + 2, K['bore'])
            bod[f'C{i+1:02d}'] = m
        for e, hs in Z['rail'].items():
            m = hs_poly(hs, out['box']) ^ Fm
            for fi, hs2 in Z['panel_core'].items(): m = m - hs_poly(hs2, out['box'])
            a, u, h = Z['tube'][e]; m = m - cyl(a, u, h, K['bore']); bod[f'R{e[0]+1:02d}-{e[1]+1:02d}'] = m
        for fi, hs in Z['panel'].items():
            m = hs_poly(hs, out['box']) ^ Fm
            for i, hs2 in Z['capg'].items(): m = m - hs_poly(hs2, out['box'])
            bod[f'panel {faces[fi]["lab"]}'] = m
        for e, (a, u, h) in Z['stick'].items(): bod[f'S{e[0]+1:02d}-{e[1]+1:02d}'] = cyl(a, u, h, K['stick'])
        out['oracle'] = bod; out['F'] = Fm; out['RP'] = RP
    return out

if __name__ == '__main__' and '--check' in sys.argv:
    M = build()
    for nm in PIECES:
        o = parts(nm, M, oracle=True); B = o['oracle']; names = list(B)
        clash = []
        for a, b in itertools.combinations(names, 2):
            v = (B[a] ^ B[b]).volume()
            if v > 1e-3: clash.append((a, b, round(v, 3)))
        out_of = [(n, round((B[n] - o['RP']).volume(), 3)) for n in names if (B[n] - o['RP']).volume() > 1e-3]
        kinds = {k: sum(1 for n in names if n.startswith(k)) for k in ('C', 'R', 'panel', 'S')}
        print(nm, kinds, 'clashes', clash[:6], 'outside', out_of[:4], 'min part vol %.1f' % min(B[n].volume() for n in names),
              'parts genus', set(B[n].genus() for n in names if n.startswith('C')))
        print('   Lc', sorted(set(round(v, 1) for v in o['Lc'].values())))
