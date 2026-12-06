"""SolidCraft commands for kit A (rounded edges) on the 1:30 L14H master. Usage: python3 kitA_sc.py out.json [PIECES]"""
import sys, os, json, itertools, numpy as np
from kitA import K, PIECES, build, parts, hs_poly, unit, m3d
_n = itertools.count(1); CMDS = []; EXPECT = {}; NAMES = {}
def cmd(_c, **p): CMDS.append({"command": _c, "params": p})
L3 = lambda v: [float(x) for x in v]
def frame(n, hint):
    x = hint - n * (hint @ n); x = unit(x); return x, np.cross(n, x)
def big_box(name, box):
    lo, hi = box; d = hi - lo
    cmd("solid.box", corner=L3(lo), length=float(d[0]), width=float(d[1]), height=float(d[2]), body_name=name, name=name)
def zone(name, hs, box):
    big_box(name, box); cur = hs_poly([], box)
    for n, o in hs:
        n = np.asarray(n, float); l = np.linalg.norm(n); nn, oo = n / l, o / l
        nxt = cur.trim_by_plane(L3(-nn), float(-oo))
        if cur.volume() - nxt.volume() < 1e-3: continue
        cur = nxt; p0 = nn * oo; e1, e2 = frame(nn, np.array([1., 0, 0]) if abs(nn[0]) < 0.9 else np.array([0, 1., 0]))
        A, B, C = p0, p0 + e1 * 50, p0 + e2 * 50
        if np.cross(B - A, C - A) @ nn > 0: B, C = C, B          # new body of a split = negative side of (B-A)x(C-A) = the n side
        pl, w = f"zp{next(_n)}", f"zw{next(_n)}"
        cmd("construct.plane.three_points", a={"point": L3(A)}, b={"point": L3(B)}, c={"point": L3(C)}, name=pl)
        cmd("solid.split_body", body=name, plane=pl, body_name=w, name=f"Trim {name}")
        cmd("solid.remove", bodies=[w], name=f"Drop {w}")
    return name
def prism(name, pts, n_in, u):
    """8-point box prism: 4 points at the top level, extruded along n_in."""
    top = pts[[0, 2, 6, 4]] if False else None
    P = np.asarray(pts); z = P @ n_in; t0 = P[z <= z.min() + 1e-9]; h = float(z.max() - z.min())
    c = t0.mean(0); x, y = frame(n_in, u); Q = sorted(t0, key=lambda p: np.arctan2((p - c) @ y, (p - c) @ x))
    cmd("sketch.create", plane={"origin": L3(Q[0]), "x_dir": L3(x), "y_dir": L3(y)}, name=f"sk {name}")
    cmd("sketch.line", points=[[float((p - Q[0]) @ x), float((p - Q[0]) @ y)] for p in Q], closed=True)
    cmd("sketch.finish"); cmd("solid.extrude", distance=h, body_name=name, name=name)
def cylinder(name, a, u, h, dia, op="new", targets=None):
    p = dict(base=L3(a), axis=L3(unit(u)), height=float(h), diameter=float(dia), operation=op, name=name)
    if op == "new": p['body_name'] = name
    else: p['targets'] = targets
    cmd("solid.cylinder", **p)

def piece_cmds(nm, M):
    o = parts(nm, M, oracle=True); P, Z, Lc, box = o['P'], o['Z'], o['Lc'], o['box']; V, faces, edges = P['V'], P['faces'], P['edges']
    Fn = f"{nm} shell"
    big_box(Fn, box); cmd("solid.combine", target=Fn, tools=[nm], operation="intersect", keep_tools=True, name=f"Copy {nm}")
    cmd("solid.shell", body=Fn, faces=[], thickness=f"{K['t']} mm", direction="inside", name=f"Shell {nm}")
    extra = []
    for e, (a, u, h) in Z['tube'].items():
        tn = f"tube {nm} {e[0]+1}-{e[1]+1}"; cylinder(tn, a, u, h, K['tube']); extra.append(tn)
    for (e, fi), prs in Z['ledge'].items():
        for k, pr in enumerate(prs):
            ln = f"ledge {nm} {e[0]+1}-{e[1]+1} {faces[fi]['lab']} {k}"; prism(ln, pr, -faces[fi]['n'], edges[e]['u']); extra.append(ln)
    cmd("solid.combine", target=Fn, tools=extra, operation="join", name=f"Join tubes+ledges {nm}")
    cmd("solid.combine", target=Fn, tools=[nm], operation="intersect", keep_tools=True, name=f"Clip {nm}")
    aux = []
    core = {}
    for fi, hs in Z['panel_core'].items(): core[fi] = zone(f"zcore {nm} {fi}", hs, box); aux.append(core[fi])
    capg = {}
    for i, hs in Z['capg'].items(): capg[i] = zone(f"zcapg {nm} {i}", hs, box); aux.append(capg[i])
    B = o['oracle']; names = dict(joints=[], rails=[], panels=[], sticks=[])
    for i, hs in Z['cap'].items():
        cn = f"{nm} J{i+1:02d}"; zone(cn, hs, box)
        cmd("solid.combine", target=cn, tools=[Fn], operation="intersect", keep_tools=True, name=f"Cap {cn}")
        for e in edges:
            if i in e:
                E_ = edges[e]; d = E_['u'] if e[0] == i else -E_['u']; base = E_['ax'] + (V[i] - E_['A'])
                cylinder(f"Bore {cn} {e[0]+1}-{e[1]+1}", base + d * (Lc[(i, e)] - K['depth']), d, K['depth'] + 2, K['bore'], op="cut", targets=[cn])
        EXPECT[cn] = B[f'C{i+1:02d}'].volume(); names['joints'].append(cn)
    for e, hs in Z['rail'].items():
        rn = f"{nm} R{e[0]+1:02d}-{e[1]+1:02d}"; zone(rn, hs, box)
        cmd("solid.combine", target=rn, tools=[Fn], operation="intersect", keep_tools=True, name=f"Rail {rn}")
        cmd("solid.combine", target=rn, tools=list(core.values()), operation="cut", keep_tools=True, name=f"Free {rn}")
        a, u, h = Z['tube'][e]; cylinder(f"Bore {rn}", a, u, h, K['bore'], op="cut", targets=[rn])
        EXPECT[rn] = B[f'R{e[0]+1:02d}-{e[1]+1:02d}'].volume(); names['rails'].append(rn)
    for fi, hs in Z['panel'].items():
        pn = f"{nm} panel {faces[fi]['lab']}"; zone(pn, hs, box)
        cmd("solid.combine", target=pn, tools=[Fn], operation="intersect", keep_tools=True, name=f"Panel {pn}")
        cmd("solid.combine", target=pn, tools=list(capg.values()), operation="cut", keep_tools=True, name=f"Corners {pn}")
        EXPECT[pn] = B[f'panel {faces[fi]["lab"]}'].volume(); names['panels'].append(pn)
    cmd("solid.remove", bodies=[Fn] + aux, name=f"Drop helpers {nm}")
    for e, (a, u, h) in Z['stick'].items():
        sn = f"{nm} S{e[0]+1:02d}-{e[1]+1:02d}"; cylinder(sn, a, u, h, K['stick'])
        EXPECT[sn] = float(np.pi * (K['stick'] / 2) ** 2 * h); names['sticks'].append(sn)
    NAMES[nm] = names

if __name__ == '__main__':
    out = sys.argv[1]; pcs = sys.argv[2].split(',') if len(sys.argv) > 2 else PIECES
    M = build(); SC = 1000 / K['scale']
    # round the half-A pieces first (edge_r = 300 mm at 1:1)
    cmd("parameters.add", name="edge_r", expression="300 mm / scale")
    for nm in pcs:
        s = M['rect'][nm][0]; nE = len({tuple(sorted((f['v'][k], f['v'][(k + 1) % len(f['v'])]))) for f in s['F'] for k in range(len(f['v']))})
        cmd("solid.fillet", body=nm, edges=[{"body": nm, "index": k} for k in range(nE)], radius="edge_r", tangent_chain=False, name=f"Round {nm}")
    for nm in pcs: piece_cmds(nm, M)
    json.dump(CMDS, open(out, 'w')); json.dump(dict(expect=EXPECT, names=NAMES), open(out.replace('.json', '_expect.json'), 'w'))
    print(len(CMDS), 'commands')
