import json, collections
o = json.load(open('fit_out.json')); r = o['results'] if isinstance(o, dict) else o
I, Cl, Ag = r[-3], r[-2], r[-1]
print('half A: kit interference', I['count'], [(x['a'], x['b'], round(x['volume_mm3'], 4)) for x in I['interferences']][:12], 'unchecked', len(I.get('unchecked') or []))
own = sum(1 for x in Ag['interferences'] if x['a'].split()[0] == x['b'] or x['b'].split()[0] == x['a'])
print('kit vs pieces: overlaps', Ag['count'], 'own piece', own, 'other piece', Ag['count'] - own, 'unchecked', len(Ag.get('unchecked') or []))
def kind(n):
    w = n.split()[1]
    return 'joint' if w.startswith('J') else 'rail' if w.startswith('R') else 'stick' if w.startswith('S') else 'panel'
cat = collections.defaultdict(list)
for x in Cl['near']:
    a, b = x['a'], x['b']; same = a.split()[0] == b.split()[0]
    cat[tuple(sorted((kind(a), kind(b)))) + ('same' if same else 'neighbour',)].append((round(x['distance_mm'], 3), a, b))
for k, v in sorted(cat.items()): print(' ', k, len(v), 'min', min(v)[0], min(v)[1:])
t = json.load(open('tri_out.json')); r = t['results'] if isinstance(t, dict) else t
I2, A2 = r[-2], r[-1]
print('pod: kit interference', I2['count'], [(x['a'], x['b'], round(x['volume_mm3'], 4)) for x in I2['interferences']][:8], 'unchecked', len(I2.get('unchecked') or []))
own = sum(1 for x in A2['interferences'] if x['a'].split()[0] == x['b'] or x['b'].split()[0] == x['a'])
print('pod: kit vs pieces', A2['count'], 'own', own, 'other', A2['count'] - own, [(x['a'], x['b'], round(x['volume_mm3'], 4)) for x in A2['interferences'] if not (x['a'].split()[0] == x['b'] or x['b'].split()[0] == x['a'])][:6])
