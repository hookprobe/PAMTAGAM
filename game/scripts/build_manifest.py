"""Build game/data/pamtagam-l14h-manifest.json from the L14H generator (the single source of the piece geometry).
usage: python3 game/scripts/build_manifest.py [repo root]      needs numpy, scipy, shapely
Prints what changed against the manifest already on disk."""
import sys, os, json, hashlib, itertools, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
R = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, '..', 'data', 'pamtagam-l14h-manifest.json')
sys.path[:0] = [R + '/alternative-research/pamtagam-l14h', R + '/generator']
from l14h_generator import build
from l14h_joints import types, corner_edges, key
from shapely.geometry import Polygon
M = build(); TW = M['TWIN']; INV = {v: k for k, v in TW.items()}
ks, n = types(M)
tid = {}; jt = {}
for k, (kk, v) in enumerate(sorted(ks.items(), key=lambda kv: -len(kv[1])), 1):
    J = f'J{k:02d}'
    for x in v: tid[x] = J
    ang = sorted(round(float(np.degrees(np.arccos(c))), 1) for c in kk[1:])
    jt[J] = dict(id=J, stickAnglesDeg=ang, cornersPerPod=len(v), key=kk)
# mirror pairs: same angles, different key
for a, b in itertools.combinations(jt, 2):
    if jt[a]['stickAnglesDeg'] == jt[b]['stickAnglesDeg']: jt[a]['mirrorOf'] = b; jt[b]['mirrorOf'] = a
r = lambda x: [round(float(v), 6) for v in x]
pieces = {}
for nm, sub in M['tri'].items():
    s = sub[0]; V = s['V']; c = V.mean(0); faces = []
    for i, f in enumerate(s['F']):
        P = V[f['v']]; nrm = np.cross(P[1]-P[0], P[2]-P[0]); nrm /= np.linalg.norm(nrm)
        if nrm @ (P[0]-c) < 0: nrm = -nrm
        faces.append(dict(slot=f'F{i+1:02d}', plane=f['plane'], vertices=[int(x) for x in f['v']], normal=r(nrm), offset=round(float(nrm @ P[0]), 6)))
    E = {}
    for fi, f in enumerate(faces):
        v = f['vertices']
        for k in range(len(v)): E.setdefault(tuple(sorted((v[k], v[(k+1) % len(v)]))), []).append(fi)
    edges = []
    for e, (fa, fb) in sorted(E.items()):
        na, nb = np.array(faces[fa]['normal']), np.array(faces[fb]['normal'])
        edges.append(dict(slot=f'S{e[0]+1:02d}-{e[1]+1:02d}', a=e[0], b=e[1], length=round(float(np.linalg.norm(V[e[1]]-V[e[0]])), 6),
                          dihedralDeg=round(float(180 - np.degrees(np.arccos(np.clip(na @ nb, -1, 1)))), 1), faces=[faces[fa]['slot'], faces[fb]['slot']]))
    corners = [dict(slot=f'J{i+1:02d}', vertex=i, jointType=tid[f'{nm}@{i+1}']) for i in range(len(V))]
    pieces[nm] = dict(id=nm, twinOf=TW.get(nm) or INV[nm], half='A' if nm in TW else 'B', volume=round(float(s['vol']), 4),
                      mesh=f'solidcraft/pieces/{nm}.stl', vertices=[r(p) for p in V], faces=faces, edges=edges, corners=corners)
# contacts inside the triangular pod: coplanar, opposite faces that overlap
def poly2d(V, f, n):
    u = np.cross(n, [1, 0, 0]);  u = np.cross(n, [0, 1, 0]) if np.linalg.norm(u) < 1e-6 else u
    u /= np.linalg.norm(u); w = np.cross(n, u)
    return lambda P: Polygon([(p @ u, p @ w) for p in P])
contacts = []; touched = set()
for a, b in itertools.combinations(pieces, 2):
    Va, Vb = np.array(pieces[a]['vertices']), np.array(pieces[b]['vertices'])
    for fa in pieces[a]['faces']:
        for fb in pieces[b]['faces']:
            na, nb = np.array(fa['normal']), np.array(fb['normal'])
            if np.allclose(na, -nb, atol=1e-6) and abs(fa['offset'] + fb['offset']) < 1e-5:
                mk = poly2d(Va, fa, na); ar = mk(Va[fa['vertices']]).intersection(mk(Vb[fb['vertices']])).area
                if ar > 1e-6:
                    contacts.append(dict(a=f"{a}.{fa['slot']}", b=f"{b}.{fb['slot']}", area=round(ar, 4))); touched |= {(a, fa['slot']), (b, fb['slot'])}
exterior = [f"{p}.{f['slot']}" for p in pieces for f in pieces[p]['faces'] if (p, f['slot']) not in touched]
for j in jt.values(): del j['key']
out = dict(meta=dict(name='PAMTAGAM L14H geometry manifest', version='0.1', units='m (1:1)', frame='generator frame: x depth a, y vertical L, z width b; triangular pod (twins mirrored across x = a)',
                     source='l14h_generator.build() + l14h_joints.types()', params={k: (None if v is None else round(float(v), 6)) for k, v in M['params'].items()},
                     allowedOrientations='60-degree steps about y, plus mirror (twin)'),
           jointTypes=list(jt.values()), pieceTypes=list(pieces.values()), podContacts=contacts, podExteriorFaces=exterior,
           house=dict(pieces=['ESA', 'SAM'], note='the white house forms where two rings meet: ESA, SAM, ESA, SAM'))
out['meta']['geometryHash'] = hashlib.sha1(json.dumps([[p['id'], p['vertices'], [c['jointType'] for c in p['corners']]] for p in out['pieceTypes']]).encode()).hexdigest()[:12]
old = json.load(open(OUT)) if os.path.exists(OUT) else None
os.makedirs(os.path.dirname(OUT), exist_ok=True); json.dump(out, open(OUT, 'w'), indent=1)
if old is None: print('new manifest')
elif old['meta'].get('geometryHash') == out['meta']['geometryHash']: print('geometry unchanged', out['meta']['geometryHash'])
else:
    print('GEOMETRY CHANGED', old['meta'].get('geometryHash'), '->', out['meta']['geometryHash'])
    if len(old['jointTypes']) != len(out['jointTypes']): print('  joint types', len(old['jointTypes']), '->', len(out['jointTypes']))
    op = {p['id']: p for p in old['pieceTypes']}
    for p in out['pieceTypes']:
        q = op.get(p['id'])
        if q is None: print('  new piece', p['id']); continue
        a, b = [c['jointType'] for c in q['corners']], [c['jointType'] for c in p['corners']]
        if a != b: print('  %s corner joints %s -> %s' % (p['id'], a, b))
        if abs(q['volume'] - p['volume']) > 1e-4: print('  %s volume %.4f -> %.4f' % (p['id'], q['volume'], p['volume']))
    for i in set(op) - {p['id'] for p in out['pieceTypes']}: print('  removed piece', i)
print('joint types', len(jt), 'corners', n)
for j in jt.values(): print(j)
for p in pieces.values(): print(p['id'], len(p['vertices']), 'v', len(p['faces']), 'f', len(p['edges']), 'e', p['volume'], [c['jointType'] for c in p['corners']])
print('contacts', len(contacts), 'exterior faces', len(exterior)); 
