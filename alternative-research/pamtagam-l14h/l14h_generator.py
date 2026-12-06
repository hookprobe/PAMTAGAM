"""PAMTAGAM-L14H: the PAMTAGAM block re-cut along the honeycomb lattice, keeping the house (one vertical cut z = zc for both halves; 0 T-junctions).
Frame as PAMTAGAM: x depth a, y vertical L, z width b; block a x L x b, a = b tan 30 deg.
  P2  diagonal          x/a + z/b = 1        (30 deg)      half A: x/a + z/b >= 1
  P5  slant through the centre, 35.26 deg = atan(1/sqrt2)  (same as PAMTAGAM)
  Q   vertical          z = zc   (zc = b - h by default: PAMTAGAM's P6 reflected through the centre)
  R   vertical          z = sqrt(3) x        (from the block's corner edge to the right-angle edge)
Half A: ESA = P5- & z >= zc;  FLO = P5- & z <= zc;  OMO = P5+ & z >= zc;  WEI = P5+ & z <= zc.
zc = 0.6 b by default (closest to today's pieces; any zc in 0.5-0.7 b keeps 14 joint types, the house and 0 T-junctions).
Twins: point reflection (rectangular pod) or mirror across x = a (triangular pod), as PAMTAGAM."""
import sys, os, numpy as np
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('../generator', '../../generator', '../gen')]
import pamtagam_generator as G
DEFAULT = dict(G.DEFAULT)
def planes(a=DEFAULT['a'], L=DEFAULT['L'], b=DEFAULT['b'], theta5=DEFAULT['theta5'], zc=None, tip=None):
    if zc is None:
        zc = 0.6 * b
    c = np.array([a/2, L/2, b/2]); P = {}
    P['x0'] = (np.array([-1., 0, 0]), 0.); P['xa'] = (np.array([1., 0, 0]), a)
    P['y0'] = (np.array([0, -1., 0]), 0.); P['yL'] = (np.array([0, 1., 0]), L)
    P['z0'] = (np.array([0, 0, -1.]), 0.); P['zb'] = (np.array([0, 0, 1.]), b)
    n2 = np.array([1/a, 0, 1/b]); P['P2'] = (n2/np.linalg.norm(n2), 1/np.linalg.norm(n2))
    t5 = np.radians(theta5); n5 = np.array([-np.sin(t5), np.cos(t5), 0]); P['P5'] = (n5, n5 @ c)
    P['Q'] = (np.array([0, 0, 1.]), zc)
    if tip: P['C'] = (np.array([0, 0, -1.]), -tip)      # optional: blunt the 30-degree ring-axis tip (z >= tip)
    nr = np.array([np.sqrt(3), 0, -1.]); nr /= np.linalg.norm(nr); P['R'] = (nr, 0.)
    return P, c, zc
def build(a=DEFAULT['a'], L=DEFAULT['L'], b=DEFAULT['b'], theta5=DEFAULT['theta5'], zc=None, tip=None):
    P, c, zc = planes(a, L, b, theta5, zc, tip)
    neg = lambda k: (-P[k][0], -P[k][1])
    box = [P[k] for k in ('x0', 'xa', 'y0', 'yL', 'z0', 'zb')]; H = box + [neg('P2')] + ([P['C']] if tip else [])
    cells = {'ESA': H + [P['P5'], neg('Q')], 'FLO': H + [P['P5'], P['Q']], 'OMO': H + [neg('P5'), neg('Q')], 'WEI': H + [neg('P5'), P['Q']]}
    def label(n, o):
        for k, (m, q) in P.items():
            if np.allclose(n, m, atol=1e-9) and abs(o - q) < 1e-9: return k
            if np.allclose(n, -m, atol=1e-9) and abs(o + q) < 1e-9: return k
        return '?'
    half = {}
    for nm, HS in cells.items():
        V, F = G._cell(HS)
        for f in F: f['plane'] = label(*HS[f['plane']])
        half[nm] = [dict(V=V, F=F, vol=G._vol(V, F), parts=[V])]
    TWIN = dict(ESA='SAM', FLO='LEX', OMO='OSO', WEI='CHI')
    def xform(sub, f):
        return [dict(V=np.array([f(p) for p in s['V']]), F=[dict(plane=q['plane'] + "'", v=q['v'][::-1]) for q in s['F']], vol=s['vol'],
                     parts=[np.array([f(p) for p in q]) for q in s['parts']]) for s in sub]
    inv = lambda p: 2*c - p; mir = lambda p: np.array([2*a - p[0], p[1], p[2]])
    rect = dict(half); tri = dict(half)
    for nm, tw in TWIN.items(): rect[tw] = xform(half[nm], inv); tri[tw] = xform(half[nm], mir)
    toy = {nm: rect[nm] for nm in ('ESA', 'FLO', 'OSO', 'CHI')}
    for nm, tw in (('ESA', 'SAM'), ('FLO', 'LEX'), ('OSO', 'OMO'), ('CHI', 'WEI')): toy[tw] = xform(rect[nm], mir)
    return dict(params=dict(a=a, L=L, b=b, theta5=theta5, zc=zc, tip=tip), planes={k: (list(v[0]), v[1]) for k, v in P.items()}, centre=c,
                rect=rect, tri=tri, toy=toy, TWIN=TWIN)
if __name__ == '__main__':
    M = build(); print('zc = %.4f m' % M['params']['zc'])
    for nm in ('ESA', 'FLO', 'OMO', 'WEI'):
        s = M['rect'][nm][0]; print(f"{nm}: {len(s['V'])} vertices, {len(s['F'])} faces, {s['vol']:.3f} m3, faces {[f['plane'] for f in s['F']]}")
