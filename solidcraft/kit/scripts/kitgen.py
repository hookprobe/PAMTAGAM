"""Generate SolidCraft commands for the PAMTAGAM 1:30 kit (joints, sticks, panels with C-clips, pin holes),
built natively on top of the master pieces ESA, FLO, OMO, WEI (twins are mirrored later).
Usage: python3 kitgen.py STAGES out.json   (STAGES: letters J P C K H, e.g. JPCKH)"""
import sys, os, json, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pamtagam_generator import build
import pamtagam_box_joints as BJ
from pamtagam_panel_holes import place
import manifold3d as m3d
from scipy.spatial import ConvexHull
from shapely.geometry import Point, Polygon, box
from shapely import affinity
from shapely.ops import unary_union

CFG = BJ.CFG                      # scale 30, stick 3.0, bore 3.2, section 6, depth 6, clear 0.6
CC = dict(thick=1.5, joint_gap=0.25, stick_gap=0.1, clip_len=5.0, clip_wall=1.0, clip_open=0.9, clip_gap=0.15,
          clip_end_gap=0.5, bridge_w=2.4)
HC = dict(dia=3.1, depth=2.0, boss_d=5.6, boss_depth=2.3)
SC = 1000.0 / CFG['scale']
PIECES = ('ESA', 'FLO', 'OMO', 'WEI')
CMDS = []; EXPECT = {}; NAMES = {}
FIXUP = json.load(open(os.environ['KIT_FIXUP'])) if os.environ.get('KIT_FIXUP') and os.path.exists(os.environ['KIT_FIXUP']) else {}
OVERRIDE = json.load(open(os.environ['KIT_OVERRIDE'])) if os.environ.get('KIT_OVERRIDE') and os.path.exists(os.environ['KIT_OVERRIDE']) else {}
_n = itertools.count(1)
def cmd(_c, **p): CMDS.append({"command": _c, "params": p})
def L3(v): return [float(x) for x in v]

def frame(n, hint=None):
    n = n / np.linalg.norm(n)
    h = np.array([1., 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1., 0])
    if hint is not None: h = hint
    x = h - n * (h @ n); x /= np.linalg.norm(x); y = np.cross(n, x)
    return x, y                    # x cross y = n

def sketch_poly(name, origin, n, pts3=None, pts2=None, xdir=None):
    """Closed polyline on the plane through origin with normal n (extrude goes along +n)."""
    x, y = frame(n, xdir)
    cmd("sketch.create", plane={"origin": L3(origin), "x_dir": L3(x), "y_dir": L3(y)}, name=name)
    if pts2 is None: pts2 = [[(p - origin) @ x, (p - origin) @ y] for p in pts3]
    cmd("sketch.line", points=[[float(a), float(b)] for a, b in pts2], closed=True)
    cmd("sketch.finish")
    return x, y

def hullm(P): return m3d.Manifold.hull_points([list(map(float, p)) for p in P])
def keep(man, n, off):
    n = np.asarray(n, float); l = np.linalg.norm(n); return man.trim_by_plane((n / l).tolist(), float(off / l))

def piece_geom(nm, M):
    sub = M['rect'][nm]; s = sub[0]; V = s['V'] * SC; F = s['F']
    tf = []
    for f in F:
        P = V[f['v']]; n = np.zeros(3)
        for k in range(len(P)): n += np.cross(P[k], P[(k + 1) % len(P)])
        m = -n / np.linalg.norm(n); tf.append(dict(m=m, o=m @ P[0], lab=f['plane'].rstrip("'"), vs=set(f['v'])))
    return sub, V, F, tf

def split_off(body, A, B, C, outward, tag):
    """Cut `body` by the plane through A, B, C and throw away the side `outward` points to.
    SolidCraft puts the new piece of a split on the negative side of the plane normal (B-A)x(C-A)."""
    nrm = np.cross(B - A, C - A)
    if nrm @ outward > 0: B, C = C, B
    pl = f"pl{next(_n)}"; w = f"w{next(_n)}"
    cmd("construct.plane.three_points", a={"point": L3(A)}, b={"point": L3(B)}, c={"point": L3(C)}, name=pl)
    cmd("solid.split_body", body=body, plane=pl, body_name=w, name=f"Trim {tag}")
    cmd("solid.remove", bodies=[w], name=f"Drop {tag}")

def build_kit(stages, M=None):
    M = M or build(); holes = place(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hole_rules_full.json')))['rules'], M)
    for nm in PIECES:
        sub, V, F, tf = piece_geom(nm, M)
        K = BJ.piece_kit(sub)
        S = CFG['section']; r = CFG['bore'] / 2
        # ---- edges and their arm sections (same maths as pamtagam_box_joints) ----
        FN = [t['m'] for t in tf]
        E = {}
        for fi, f in enumerate(F):
            v = f['v']
            for k in range(len(v)): E.setdefault(tuple(sorted((v[k], v[(k + 1) % len(v)]))), []).append(fi)
        sec = {}
        for e, fs in E.items():
            a, b = V[e[0]], V[e[1]]; u = (b - a) / np.linalg.norm(b - a); m1, m2 = FN[fs[0]], FN[fs[1]]
            A = np.array([m1, m2, u])
            eps = 0.01   # arms stick 0.01 mm out of the faces so the intersect never meets coincident faces
            corners = [np.linalg.solve(A, [al, be, 0]) for al, be in ((-eps, -eps), (S, -eps), (S, S), (-eps, S))]
            centre = np.linalg.solve(A, [S / 2, S / 2, 0]); sec[e] = (u, corners, centre, fs)
        jn = {}
        if 'J' in stages:
            for i, J in K['joints'].items():
                arms = []
                for e in [e for e in E if i in e]:
                    u, corners, centre, _ = sec[e]; d = u if e[0] == i else -u
                    org = V[i] - d * 2 * S
                    an = f"arm {nm} {i+1} {len(arms)}"
                    sketch_poly(f"sk {an}", org, d, pts3=[V[i] + q - d * 2 * S for q in corners])
                    cmd("solid.extrude", distance=round(J['Larm'] + 2 * S, 6), body_name=an, name=an)
                    arms.append((an, d, centre))
                jname = f"{nm} J{i+1:02d}"; jn[i] = jname
                strat = OVERRIDE.get(jname, 'trim_each')
                order = list(range(len(arms)))
                if strat.startswith('rot'): k_ = int(strat[3:]); order = order[k_:] + order[:k_]
                if strat in ('trim_each',) or strat.startswith('rot'):
                    for an, _, _ in arms:
                        cmd("solid.combine", target=an, tools=[nm], operation="intersect", keep_tools=True, name=f"Trim {an}")
                    t0 = arms[order[0]][0]
                    for k_ in order[1:]:
                        cmd("solid.combine", target=t0, tools=[arms[k_][0]], operation="join", name=f"Join {jname} {k_}")
                    cmd("body.rename", body=t0, name=jname)
                else:   # join_then_trim
                    cmd("solid.combine", target=arms[0][0], tools=[a_[0] for a_ in arms[1:]], operation="join", name=f"Join {jname}")
                    cmd("body.rename", body=arms[0][0], name=jname)
                    cmd("solid.combine", target=jname, tools=[nm], operation="intersect", keep_tools=True, name=f"Trim {jname}")
                for an, d, centre in arms:
                    cmd("solid.cylinder", base=L3(V[i] + centre + d * J['L0']), axis=L3(d), height=CFG['depth'] + 5,
                        diameter=CFG['bore'], operation="cut", targets=[jname], name=f"Bore {an}")
                EXPECT[jname] = float(J['man'].volume())
            for s_ in K['sticks']:
                e = s_['edge']; sn = f"{nm} S{e[0]+1:02d}-{e[1]+1:02d}"
                u = (s_['b'] - s_['a']) / np.linalg.norm(s_['b'] - s_['a'])
                cmd("solid.cylinder", base=L3(s_['a']), axis=L3(u), height=round(float(s_['length']), 6), diameter=CFG['stick'],
                    operation="new", body_name=sn, name=sn)
                EXPECT[sn] = float(np.pi * (CFG['stick'] / 2) ** 2 * s_['length'])
        pn = {}
        if 'P' in stages:
            # one panel per real face of the piece: the face polygon pushed in by `thick`, mitred on the bisector
            # of every convex edge; a reflex edge needs no cut (the two prisms only meet along the edge there);
            # a non-convex face is split into convex halves first, which are joined back face to face.
            Ed = {}
            for fi, f in enumerate(F):
                v = f['v']
                for k in range(len(v)): Ed.setdefault(tuple(sorted((v[k], v[(k + 1) % len(v)]))), []).append(fi)
            def convex_edge(e, fi, gi):
                far = [V[v] for v in F[gi]['v'] if v not in e]
                return max((p - V[e[0]]) @ tf[fi]['m'] for p in far) > 1e-9
            c2 = lambda p, q: p[0] * q[1] - p[1] * q[0]
            def is_convex(Q):
                cr = np.array([c2(Q[(k + 1) % len(Q)] - Q[k], Q[(k + 2) % len(Q)] - Q[(k + 1) % len(Q)]) for k in range(len(Q))])
                return np.all(cr > -1e-9) or np.all(cr < 1e-9)
            for fi, f in enumerate(F):
                t = tf[fi]; m, o, lab = t['m'], t['o'], t['lab']; vs = list(f['v'])
                x, y = frame(m); o_pt = V[vs[0]]
                Q = np.array([[(V[v] - o_pt) @ x, (V[v] - o_pt) @ y] for v in vs])
                subs = [list(range(len(vs)))]
                if not is_convex(Q):
                    done = False
                    area = sum(c2(Q[k], Q[(k + 1) % len(Q)]) for k in range(len(Q)))
                    turn = [c2(Q[k] - Q[k - 1], Q[(k + 1) % len(Q)] - Q[k]) for k in range(len(Q))]
                    reflex = [k for k in range(len(Q)) if turn[k] * area < -1e-9]     # split from a reflex corner only
                    for i in reflex:
                        for j in range(len(vs)):
                            if done or abs(i - j) in (0, 1, len(vs) - 1): continue
                            s1 = list(range(min(i, j), max(i, j) + 1)); s2 = list(range(max(i, j), len(vs))) + list(range(0, min(i, j) + 1))
                            if is_convex(Q[s1]) and is_convex(Q[s2]): subs = [s1, s2]; done = True
                    assert done, (nm, lab)
                bodies = []
                for si, sp in enumerate(subs):
                    body = f"{nm} panel {lab}" + (f" half{si+1}" if len(subs) > 1 else "")
                    poly = Q[sp]; top3 = np.array([V[vs[k]] for k in sp])
                    cmd("sketch.create", plane={"origin": L3(o_pt), "x_dir": L3(x), "y_dir": L3(y)}, name=f"sk {body}")
                    cmd("sketch.line", points=[[float(a_), float(b_)] for a_, b_ in poly], closed=True)
                    cmd("sketch.finish")
                    cmd("solid.extrude", distance=CC['thick'], body_name=body, name=body)
                    cur = hullm(np.r_[top3, top3 + m * CC['thick']])
                    for k in range(len(sp)):
                        i0, i1 = sp[k], sp[(k + 1) % len(sp)]
                        if (i1 - i0) % len(vs) not in (1, len(vs) - 1): continue          # the split diagonal
                        e = tuple(sorted((vs[i0], vs[i1]))); gi = [g for g in Ed[e] if g != fi][0]
                        if not convex_edge(e, fi, gi): continue                           # reflex edge: no mitre
                        mg, og = tf[gi]['m'], tf[gi]['o']
                        nf = m - mg; off = o - og; ln = np.linalg.norm(nf); nf, off = nf / ln, off / ln   # waste: deeper under f than under g
                        nxt = keep(cur, -nf, -off)
                        if cur.volume() - nxt.volume() < 0.05: continue
                        cur = nxt
                        A = V[vs[i0]]; B = V[vs[i1]]; C = A + m + mg
                        split_off(body, A, B, C, nf, body)
                    EXPECT[body] = float(cur.volume()); bodies.append(body)
                if len(bodies) > 1:
                    cmd("solid.combine", target=bodies[0], tools=bodies[1:], operation="join", name=f"Join {nm} panel {lab}")
                    cmd("body.rename", body=bodies[0], name=f"{nm} panel {lab}")
                    EXPECT[f"{nm} panel {lab}"] = sum(EXPECT.pop(b_) for b_ in bodies)
                pn[lab] = f"{nm} panel {lab}"
        if 'C' in stages:
            rs = CFG['stick'] / 2; ri = rs + CC['clip_gap']; ro = ri + CC['clip_wall']
            for s_ in K['sticks']:
                a, b = s_['a'], s_['b']; Ls = np.linalg.norm(b - a); u = (b - a) / Ls; e = s_['edge']
                j0, j1 = K['joints'][e[0]], K['joints'][e[1]]
                lo = (j0['Larm'] - j0['L0']) + CC['clip_end_gap'] + CC['clip_len'] / 2   # clip stays on the visible stick
                hi = Ls - (j1['Larm'] - j1['L0']) - CC['clip_end_gap'] - CC['clip_len'] / 2
                fs = [t for t in tf if e[0] in t['vs'] and e[1] in t['vs']]
                fa, fb = [i_ for i_, t in enumerate(tf) if e[0] in t['vs'] and e[1] in t['vs']]
                farb = [V[v] for v in F[fb]['v'] if v not in e]
                if max((p - V[e[0]]) @ tf[fa]['m'] for p in farb) < 1e-9:
                    EXPECT.setdefault('_reflex_sticks', []).append(f"{nm} S{e[0]+1:02d}-{e[1]+1:02d}"); continue   # inner corner: no panel to hang a clip from
                for idx, t in enumerate(fs):
                    if t['lab'] not in pn or hi < lo: continue
                    oth = [q for q in fs if q is not t][0]
                    span = hi - lo; step = CC['clip_len'] + CC['clip_end_gap']
                    if span >= 2 * step: plan = {0: [lo, hi], 1: [(lo + hi) / 2]}       # 3 clips, never side by side
                    elif span >= step: plan = {0: [lo], 1: [hi]}
                    else: plan = {0: [(lo + hi) / 2], 1: []}
                    for c0 in plan[idx]:
                        tt = round((c0 - lo) / span, 2) if span > 0 else 0.5; ctr = a + u * c0
                        m = t['m']; X = np.cross(u, m); Y = -m                 # Y points out through the panel face
                        dface = m @ ctr - t['o']                                 # depth of the stick axis below the face
                        ring = Point(0, 0).buffer(ro, 16).difference(Point(0, 0).buffer(ri, 16))
                        ring = ring.intersection(box(-10, -CC['clip_open'], 10, 10))              # snap opening on the far side
                        bridge = box(-CC['bridge_w'] / 2, 0, CC['bridge_w'] / 2, dface).difference(Point(0, 0).buffer(ri, 16))
                        prof = unary_union([ring, bridge])
                        # stay 0.2 mm clear of the other face's panel zone and inside the own face
                        m2 = oth['m']; gx, gy = m2 @ X, m2 @ Y; lim = oth['o'] + CC['thick'] + 0.2 - m2 @ ctr
                        big = 50
                        hp = Polygon([(-big, -big), (big, -big), (big, big), (-big, big)])
                        # half-plane gx*X + gy*Y >= lim
                        nrm = np.array([gx, gy]); nn = np.linalg.norm(nrm); nrm /= nn; lim /= nn
                        tang = np.array([-nrm[1], nrm[0]]); base = nrm * lim
                        hp = Polygon([base + tang * big, base - tang * big, base - tang * big + nrm * big, base + tang * big + nrm * big])
                        prof = prof.intersection(hp).intersection(box(-big, -big, big, dface))
                        if prof.is_empty: continue
                        if prof.geom_type != 'Polygon': prof = max(prof.geoms, key=lambda g: g.area)
                        prof = prof.simplify(0.002)
                        cn = f"clip {nm} {e[0]+1}-{e[1]+1} {t['lab']} {tt}"
                        sketch_poly(f"sk {cn}", ctr - u * CC['clip_len'] / 2, u, pts2=list(prof.exterior.coords)[:-1], xdir=X)
                        cmd("solid.extrude", distance=CC['clip_len'], body_name=cn, name=cn)
                        cmd("solid.combine", target=pn[t['lab']], tools=[cn], operation="join", name=f"Join {cn}")
                        EXPECT.setdefault('_clips', {}).setdefault(nm, 0); EXPECT['_clips'][nm] += 1
        if 'K' in stages and pn:
            # keep-outs: every joint arm grown by joint_gap (section and length), and a sleeve 0.1 mm round every stick
            g = CC['joint_gap']; eps = 0.01; ko = []
            for i, J in K['joints'].items():
                for e in [e for e in E if i in e]:
                    u, _, _, fs = sec[e]; d = u if e[0] == i else -u
                    A_ = np.array([FN[fs[0]], FN[fs[1]], u])
                    cr = [np.linalg.solve(A_, [al, be, 0]) for al, be in ((-g, -g), (S + g, -g), (S + g, S + g), (-g, S + g))]
                    kn = f"ko {nm} {i+1} {e[0]+1}-{e[1]+1}"
                    sketch_poly(f"sk {kn}", V[i] - d * (2 * S + g), d, pts3=[V[i] + q - d * (2 * S + g) for q in cr])
                    cmd("solid.extrude", distance=round(J['Larm'] + 2 * g + 2 * S, 6), body_name=kn, name=kn)
                    cmd("solid.combine", target=kn, tools=[nm], operation="intersect", keep_tools=True, name=f"Trim {kn}")
                    ko.append(kn)
            for s_ in K['sticks']:
                kn = f"ko {nm} sleeve {s_['edge'][0]+1}-{s_['edge'][1]+1}"; u = (s_['b'] - s_['a']) / np.linalg.norm(s_['b'] - s_['a'])
                cmd("solid.cylinder", base=L3(s_['a']), axis=L3(u), height=float(s_['length']), diameter=CFG['stick'] + 2 * CC['stick_gap'],
                    operation="new", body_name=kn, name=kn)
                ko.append(kn)
            for lab, body in pn.items():
                cmd("solid.combine", target=body, tools=ko, operation="cut", keep_tools=True, name=f"Clear {body}")
                fx = FIXUP.get(body)
                if fx:                                   # crumbs the cut left as separate bodies; keep the name on the panel
                    if fx['remove']:
                        cr = []
                        for rb in fx['remove']:
                            cn_ = f"crumb {next(_n)}"; cmd("body.rename", body=rb, name=cn_); cr.append(cn_)
                        cmd("solid.remove", bodies=cr, name=f"Drop crumbs {body}")
                    if fx['main'] != body: cmd("body.rename", body=fx['main'], name=body)
            cmd("solid.remove", bodies=ko, name=f"Drop keep-outs {nm}")
        if 'H' in stages and pn:
            for hi_, h in enumerate([h for h in holes if h['piece'] == nm]):
                lab = h['face'].rstrip("'"); p = np.array(h['pos']) * SC; n = np.array(h['n'])
                if lab not in pn: continue
                bn = f"boss {nm} {hi_+1}"
                cmd("solid.cylinder", base=L3(p + n * 0.01), axis=L3(-n), height=HC['boss_depth'], diameter=HC['boss_d'], operation="new", body_name=bn, name=bn)
                cmd("solid.combine", target=bn, tools=[nm], operation="intersect", keep_tools=True, name=f"Trim {bn}")
                cmd("solid.combine", target=pn[lab], tools=[bn], operation="join", name=f"Join {bn}")
                cmd("solid.cylinder", base=L3(p + n * 0.1), axis=L3(-n), height=HC['depth'] + 0.1, diameter=HC['dia'], operation="cut",
                    targets=[pn[lab]], name=f"Pin hole {nm} {hi_+1}")
                EXPECT.setdefault('_holes', {}).setdefault(nm, 0); EXPECT['_holes'][nm] += 1
        NAMES[nm] = dict(joints=list(jn.values()), sticks=[f"{nm} S{s_['edge'][0]+1:02d}-{s_['edge'][1]+1:02d}" for s_ in K['sticks']] if 'J' in stages else [],
                         panels=list(pn.values()) if isinstance(pn, dict) else [])
    return CMDS, EXPECT, NAMES

if __name__ == '__main__':
    stages = sys.argv[1]; out = sys.argv[2]
    C, X, N = build_kit(stages)
    json.dump(C, open(out, 'w')); json.dump(dict(expect=X, names=N), open(out.replace('.json', '_expect.json'), 'w'))
    print(len(C), 'commands')
