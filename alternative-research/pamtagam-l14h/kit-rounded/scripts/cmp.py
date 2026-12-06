import json, sys
o = json.load(open(sys.argv[1])); r = o['results'] if isinstance(o, dict) else o
X = json.load(open(sys.argv[2]))['expect']
B = {b['name']: b for b in r[-1]['bodies']}
worst = 0; bad = []
for k, v in X.items():
    if k not in B: bad.append(('missing', k)); continue
    d = abs(B[k]['volume_mm3'] / v - 1); worst = max(worst, d)
    if d > 2e-3: bad.append((k, round(B[k]['volume_mm3'], 1), round(v, 1)))
odd = [n for n in B if n not in X and n not in ('ESA','FLO','OMO','WEI','SAM','LEX','OSO','CHI')]
print('bodies', len(B), 'expected', len(X), 'worst rel dev %.2e' % worst, 'bad', bad[:8], 'extra bodies', odd[:10])
print('warnings', [(x.get('name'), x.get('warning')) for x in r if isinstance(x, dict) and x.get('warning')][:5])
