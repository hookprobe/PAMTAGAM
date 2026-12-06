"""Embed the geometry manifest into the M1 prototype page.
usage: python3 game/scripts/build_prototype.py   (run from the repo root)"""
import json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(root, 'data', 'pamtagam-l14h-manifest.json')))
pieces = {p['id']: dict(twin=p['twinOf'], V=p['vertices'], F=[f['vertices'] for f in p['faces']], N=[f['normal'] for f in p['faces']],
                        J=[c['jointType'] for c in sorted(p['corners'], key=lambda c: c['vertex'])]) for p in m['pieceTypes']}
data = dict(pieces=pieces, contacts=[[c['a'].split('.')[0], c['b'].split('.')[0]] for c in m['podContacts']],
            mirror={j['id']: j['mirrorOf'] for j in m['jointTypes'] if 'mirrorOf' in j})
src = open(os.path.join(root, 'prototype', 'index.template.html'), encoding='utf-8').read()
assert '/*__DATA__*/' in src
out = os.path.join(root, 'prototype', 'index.html')
open(out, 'w', encoding='utf-8').write(src.replace('/*__DATA__*/', json.dumps(data, separators=(',', ':'))))
print('wrote', out, os.path.getsize(out), 'bytes')
