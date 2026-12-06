"""
PAMTAGAM parametric generator - one half-pod of 4 pieces, cut from a block by 5 planes.

Driving parameters (metres / degrees). Everything else is solved from them:
    a      block depth  (x)          default 4.4818
    L      block length (y)          default 10.8512
    b      block height of the cross-section (z)  default 7.7395
    theta5 angle of the vertical cut P5 (deg)      default 35.31

Construction (corner frame: origin at block corner, x in [0,a], y in [0,L], z in [0,b]):
    P2  diagonal   x/a + z/b = 1                          -> splits the block into two half-pods
    P5  vertical, through the block centre c, rotated theta5 -> front (body+support) / back (leg+wing)
    P6  horizontal z = h                                   -> body above / support foot below
    P4  normal (0, sin phi, -cos phi)                       -> body / support upright
    P7  general plane                                      -> leg / wing
    h, phi, d4 and P7 (3 numbers) = 6 unknowns, fixed by 6 coincidences that make the
    lines of the two halves land on each other (single lines, flush faces):
      C1  P7 passes through block corner (a, 0, b)
      C2  P5, P4, P7 meet in one line that hits the block face x = a ...
      C3  ... and the diagonal P2 (same line)
      C4  P7 meets P2 and the far face y = L on the mirrored P6
      C5  P7 meets x = a, y = L on the mirrored P4
      C6  mirrored P6 passes through the point where P5 and P4 hit x = 0
    ("mirrored" = point-reflected through the block centre, i.e. the plane the other half uses.)

Half A (+P2 side, contains corner x=a,z=b):
    ESA body    = H & P5- & z>=h & P4-
    FLO support = H & P5- & (z<=h  |  P4+)      (two convex parts, non-convex piece)
    OMO leg     = H & P5+ & P7-
    WEI wing    = H & P5+ & P7+
Half B = half A point-reflected through the block centre -> SAM, LEX, OSO, CHI.
Rectangular pod (SolidWorks P+M)   = A + point-reflected A.
Triangular pod (parametric .blend) = A + A mirrored across x = a.
Toy / tower pod (PAMTAGAM-FULL.STL, Blender towers, furnished PAMTAGAM-Assembly)
                                   = {ESA, FLO, OSO, CHI} as placed in the rectangle + their mirror across x = a.
"""
import numpy as np, itertools, json

import math as _m
SOLIDWORKS = dict(a=4.4818, L=10.8512, b=7.7395, theta5=35.3099)      # as drawn in SolidWorks
# Canonical (corrected) model: b and L from SolidWorks; a = b*tan(30 deg) and tan(theta5) = 1/sqrt(2)
# make every honeycomb angle exact (60 / 120 deg), so pods close perfectly in rings of 3 and 6.
DEFAULT = dict(a=7.7395/_m.sqrt(3), L=10.8512, b=7.7395, theta5=_m.degrees(_m.atan(1/_m.sqrt(2))))
_GUESS_UNUSED = np.array([np.radians(35.3099), 3.3262, np.radians(34.3425), -1.4786,
                   np.arctan2(-0.1401, 0.5099), np.arcsin(-0.8487), -4.2833])

def _planes(a, L, b, x):
    t5, h, f4, d4, u, v, d7 = x
    c = np.array([a/2, L/2, b/2]); P = {}
    P['x0'] = (np.array([-1., 0, 0]), 0.);  P['xa'] = (np.array([1., 0, 0]), a)
    P['y0'] = (np.array([0, -1., 0]), 0.);  P['yL'] = (np.array([0, 1., 0]), L)
    P['z0'] = (np.array([0, 0, -1.]), 0.);  P['zb'] = (np.array([0, 0, 1.]), b)
    n2 = np.array([1/a, 0, 1/b]); P['P2'] = (n2/np.linalg.norm(n2), 1/np.linalg.norm(n2))
    n5 = np.array([-np.sin(t5), np.cos(t5), 0]); P['P5'] = (n5, n5 @ c)
    P['P6'] = (np.array([0, 0, 1.]), h)
    n4 = np.array([0, np.sin(f4), -np.cos(f4)]); P['P4'] = (n4, d4)
    n7 = np.array([np.cos(v)*np.cos(u), np.cos(v)*np.sin(u), np.sin(v)]); P['P7'] = (n7, d7)
    for k in ('P6', 'P4', 'P7'):
        n, o = P[k]; P[k+'s'] = (n, 2*n @ c - o)
    return P, c

def _meet(P, *ks):
    return np.linalg.solve(np.array([P[k][0] for k in ks]), np.array([P[k][1] for k in ks]))

def _ev(P, k, q): n, o = P[k]; return n @ q - o

def _residual(a, L, b, x):
    P, c = _planes(a, L, b, x)
    return np.array([
        _ev(P, 'P7', np.array([a, 0, b])),
        _ev(P, 'P7', _meet(P, 'xa', 'P5', 'P4')),
        _ev(P, 'P7', _meet(P, 'P2', 'P5', 'P4')),
        _ev(P, 'P7', _meet(P, 'yL', 'P2', 'P6s')),
        _ev(P, 'P7', _meet(P, 'xa', 'yL', 'P4s')),
        _ev(P, 'P6s', _meet(P, 'x0', 'P5', 'P4'))])


def closed_form(a, L, b, theta5):
    """Exact solution of the 6 coincidences. With k = a*tan(theta5)/L and S = sqrt(1+38k^2+32k^3+9k^4):
        P6:  z = h,             h = b (S - 1 - 3k^2) / (8k)
        P4:  z = p y + q,       p = -b (3+9k+17k^2+3k^3-(3+k)S) / (4kL(k^2+4k-1)),  q = b (1+k+19k^2+3k^3-(1+k)S) / (4k(k^2+4k-1))
        P7:  z = r x + s y + w, r = b (k^2-4k-1+S) / (2a(k^2+4k-1)),  s = -q/L,  w = b (k^2+12k-1-S) / (2(k^2+4k-1))
    k^2+4k-1 = 0 (k = sqrt5-2) is a removable 0/0; it is evaluated as the limit."""
    from math import sqrt, tan, radians, atan2, asin, atan, cos
    def coef(k):
        S = sqrt(1 + 38*k*k + 32*k**3 + 9*k**4); den = k*k + 4*k - 1
        h = b*(S - 1 - 3*k*k)/(8*k)
        p = -b*(3 + 9*k + 17*k*k + 3*k**3 - (3 + k)*S)/(4*k*L*den)
        q = b*(1 + k + 19*k*k + 3*k**3 - (1 + k)*S)/(4*k*den)
        r = b*(k*k - 4*k - 1 + S)/(2*a*den)
        w = b*(k*k + 12*k - 1 - S)/(2*den)
        return np.array([h, p, q, r, -q/L, w])
    k = a*tan(radians(theta5))/L
    if abs(k*k + 4*k - 1) < 1e-5: c = (coef(k - 2e-5) + coef(k + 2e-5))/2
    else: c = coef(k)
    h, p, q, r, s_, w = c
    f4 = atan(p); d4 = -q*cos(f4)
    n7 = np.array([r, s_, -1.0]); N = np.linalg.norm(n7); n7 /= N
    return np.array([radians(theta5), h, f4, d4, atan2(n7[1], n7[0]), asin(n7[2]), -w/N]), k

def solve(a=DEFAULT['a'], L=DEFAULT['L'], b=DEFAULT['b'], theta5=DEFAULT['theta5']):
    """Return the full plane set for the driving parameters (closed form; residual reported as a check)."""
    x, k = closed_form(a, L, b, theta5)
    P, c = _planes(a, L, b, x)
    return P, c, x, float(np.abs(_residual(a, L, b, x)).max())

# ---- convex cell from half-spaces (n.p <= o), no scipy needed ----
def _cell(HS, tol=1e-9):
    HS = [(np.asarray(n, float), float(o)) for n, o in HS]
    pts = []
    for (n1, o1), (n2, o2), (n3, o3) in itertools.combinations(HS, 3):
        A = np.array([n1, n2, n3])
        if abs(np.linalg.det(A)) < 1e-12: continue
        p = np.linalg.solve(A, [o1, o2, o3])
        if all(n @ p <= o + 1e-7 for n, o in HS): pts.append(p)
    V = []
    for p in pts:
        if not any(np.linalg.norm(p - q) < 1e-7 for q in V): V.append(p)
    V = np.array(V); cen = V.mean(0); faces = []; used = set()
    for i, (n, o) in enumerate(HS):
        on = [k for k, p in enumerate(V) if abs(n @ p - o) < 1e-7]
        if len(on) < 3: continue
        key = tuple(sorted(on))
        if key in used: continue
        used.add(key)
        P = V[on]; m = P.mean(0); e1 = P[0] - m; e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
        ang = np.arctan2((P - m) @ e2, (P - m) @ e1)
        faces.append(dict(plane=i, v=[on[k] for k in np.argsort(ang)]))
    return V, faces

def _vol(V, faces):
    s = 0
    for f in faces:
        P = V[f['v']]
        for k in range(1, len(P)-1): s += np.dot(P[0], np.cross(P[k], P[k+1]))
    return s / 6


def _merge(parts, tol=1e-7):
    """Union of convex cells that touch face-to-face -> one solid with single faces.
    Coplanar faces are combined, shared interfaces cancel, collinear points are dropped."""
    V = []
    def vid(p):
        for i, q in enumerate(V):
            if np.linalg.norm(p - q) < tol: return i
        V.append(np.asarray(p, float)); return len(V) - 1
    loops = []
    for s in parts:
        for f in s['F']:
            loops.append((f['plane'], [vid(s['V'][k]) for k in f['v']]))
    def split(loop):          # insert every vertex lying on an edge (T-junctions)
        out = []
        for k in range(len(loop)):
            i, j = loop[k], loop[(k+1) % len(loop)]; a, b = V[i], V[j]; d = b - a; L2 = d @ d
            mids = []
            for m, p in enumerate(V):
                if m in (i, j): continue
                t = (p - a) @ d / L2
                if 1e-9 < t < 1 - 1e-9 and np.linalg.norm(a + t*d - p) < tol: mids.append((t, m))
            out += [i] + [m for t, m in sorted(mids)]
        return out
    def normal(loop):
        n = np.zeros(3)
        for k in range(len(loop)): n += np.cross(V[loop[k]], V[loop[(k+1) % len(loop)]])
        return n / np.linalg.norm(n)
    groups = []                 # by unoriented plane
    for lab, lp in loops:
        n = normal(lp); o = n @ V[lp[0]]
        for g in groups:
            if abs(abs(g['n'] @ n) - 1) < 1e-9 and abs(o * np.sign(g['n'] @ n) - g['o']) < tol:
                g['l'].append((lab, split(lp))); break
        else: groups.append(dict(n=n, o=o, l=[(lab, split(lp))]))
    F = []
    for g in groups:
        E = []
        for lab, lp in g['l']:
            E += [(lp[k], lp[(k+1) % len(lp)]) for k in range(len(lp))]
        E = [e for e in E if (e[1], e[0]) not in E]        # shared interface edges cancel
        nxt = {}
        for a, b in E: nxt[a] = b
        lab = g['l'][0][0]
        while nxt:
            a = next(iter(nxt)); lp = [a]
            while nxt[lp[-1]] != a: lp.append(nxt.pop(lp[-1]))
            nxt.pop(lp[-1]); F.append(dict(plane=lab, v=lp))
    def collinear(i, f):
        lp = f['v']; k = lp.index(i); a, b = V[lp[k-1]], V[lp[(k+1) % len(lp)]]
        return np.linalg.norm(np.cross(V[i] - a, b - a)) < tol * max(1, np.linalg.norm(b - a))
    for i in range(len(V)):
        inc = [f for f in F if i in f['v']]
        if inc and all(collinear(i, f) for f in inc):
            for f in inc: f['v'].remove(i)
    used = sorted({i for f in F for i in f['v']}); re = {i: k for k, i in enumerate(used)}
    V2 = np.array([V[i] for i in used]); F2 = [dict(plane=f['plane'], v=[re[i] for i in f['v']]) for f in F]
    return dict(V=V2, F=F2, vol=_vol(V2, F2))

def build(a=DEFAULT['a'], L=DEFAULT['L'], b=DEFAULT['b'], theta5=DEFAULT['theta5'], inset=0.0):
    """Return dict with planes and the 8 pieces of the rectangular pod and of the triangular pod.
    inset > 0 sets every face of every piece back by that distance (toy gap)."""
    P, c, x, res = solve(a, L, b, theta5)
    neg = lambda k: (-P[k][0], -P[k][1])
    box = [P[k] for k in ('x0', 'xa', 'y0', 'yL', 'z0', 'zb')]
    H = box + [neg('P2')]                                  # half A: x/a+z/b >= 1
    cells = {
        'ESA': [H + [P['P5'], neg('P6'), P['P4']]],
        # support = foot + upright. The upright's P6 boundary is internal (it joins the foot), so with an inset it is
        # extended by the same amount instead of being set back; the two parts then still meet face to face.
        'FLO': [H + [P['P5'], P['P6']], H + [P['P5'], neg('P6') + ('internal',), neg('P4')]],
        'OMO': [H + [neg('P5'), P['P7']]],
        'WEI': [H + [neg('P5'), neg('P7')]],
    }
    names = {}
    for k, v in P.items(): names[k] = v
    def label(n, o):
        for k, (m, q) in P.items():
            if np.allclose(n, m, atol=1e-9) and abs(o - q) < 1e-9: return k
            if np.allclose(n, -m, atol=1e-9) and abs(o + q) < 1e-9: return k
        return '?'
    half = {}
    for nm, parts in cells.items():
        sub = []
        for HS in parts:
            HS2 = [(h[0], h[1] + inset) if len(h) > 2 else (h[0], h[1] - inset) for h in HS]
            HS = [(h[0], h[1]) for h in HS]
            V, F = _cell(HS2)
            for f in F: f['plane'] = label(*HS[f['plane']])
            sub.append(dict(V=V, F=F, vol=_vol(V, F)))
        half[nm] = [dict(_merge(sub), parts=[s['V'] for s in sub])] if len(sub) > 1 else [dict(sub[0], parts=[sub[0]['V']])]
    TYPE = dict(ESA='body', SAM='body', OSO='legs', OMO='legs', CHI='wings', WEI='wings', FLO='supports', LEX='supports')
    POL = dict(ESA='+', OSO='+', WEI='+', LEX='+', SAM='-', OMO='-', CHI='-', FLO='-')
    TWIN = dict(ESA='SAM', FLO='LEX', OMO='OSO', WEI='CHI')
    def xform(sub, f):
        out = []
        for s in sub:
            V = np.array([f(p) for p in s['V']])
            F = [dict(plane=q['plane'] + "'", v=q['v'][::-1]) for q in s['F']]   # reflection flips winding
            out.append(dict(V=V, F=F, vol=s['vol'], parts=[np.array([f(p) for p in q]) for q in s['parts']]))
        return out
    inv = lambda p: 2*c - p
    mir = lambda p: np.array([2*a - p[0], p[1], p[2]])
    rect = {nm: half[nm] for nm in half}; tri = {nm: half[nm] for nm in half}
    for nm, tw in TWIN.items():
        rect[tw] = xform(half[nm], inv); tri[tw] = xform(half[nm], mir)
    # toy / tower pod: the other half {ESA, FLO, OSO, CHI} (as placed in the rectangle) + its mirror across x = a
    toy = {nm: rect[nm] for nm in ('ESA', 'FLO', 'OSO', 'CHI')}
    for nm, tw in (('ESA', 'SAM'), ('FLO', 'LEX'), ('OSO', 'OMO'), ('CHI', 'WEI')):
        toy[tw] = xform(rect[nm], mir)
    return dict(params=dict(a=a, L=L, b=b, theta5=theta5), solved=dict(
                    h=x[1], phi4_deg=np.degrees(x[2]), d4=x[3], P7_normal=list(P['P7'][0]), d7=x[6], closure_m=res),
                planes={k: (list(v[0]), v[1]) for k, v in P.items()}, centre=c,
                rect=rect, tri=tri, toy=toy, TYPE=TYPE, POL=POL, TWIN=TWIN)

def to_obj(pod, path, scale=1.0):
    lines = []; base = 1
    for nm, sub in pod.items():
        for j, s in enumerate(sub):
            lines.append(f'o {nm}' + (f'_part{j+1}' if len(sub) > 1 else ''))
            for p in s['V']: lines.append('v %.6f %.6f %.6f' % tuple(p*scale))
            for f in s['F']: lines.append('f ' + ' '.join(str(base + k) for k in f['v']))
            base += len(s['V'])
    open(path, 'w').write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    M = build()
    print(json.dumps(M['solved'], indent=1, default=float))
    for k in ('rect', 'tri'):
        print(k, {nm: round(sum(s['vol'] for s in sub), 3) for nm, sub in M[k].items()})
