set -e
# usage: SOLIDCRAFT=/path/to/solidcraft-cli bash kit_fullbuild.sh   (run from anywhere)
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE/../../../generator"
rm -f "$HERE/fixup.json"
python3 kitgen.py JPCK "$HERE"/kPCK.json >/dev/null
cd "$HERE" && OUT=kPCK_full.json python3 build_master130.py master_splits.json kPCK.json
"${SOLIDCRAFT:-solidcraft-cli}" run kPCK_full.json --results --json-out oPCK.json >/dev/null 2>e.txt || { tail -2 e.txt; exit 1; }
python3 - <<'P'
import json
o=json.load(open('oPCK.json')); r=o['results'] if isinstance(o,dict) else o
B={b['name']:b['volume_mm3'] for b in r[-1]['bodies']}; fix={}
for x in r:
    if isinstance(x,dict) and str(x.get('name','')).startswith('Clear ') and x.get('created_bodies'):
        body=x['name'][6:]; c=[body]+x['created_bodies']; v={n:B.get(n,0) for n in c}; main=max(v,key=v.get)
        fix[body]=dict(main=main,remove=[n for n in c if n!=main],vols=v)
print('crumbs',{k:{n:round(x,3) for n,x in v['vols'].items()} for k,v in fix.items()})
json.dump(fix,open('fixup.json','w'))
P
cd "$HERE/../../../generator" && KIT_FIXUP="$HERE/fixup.json" python3 kitgen.py JPCKH "$HERE"/kAll.json
cd "$HERE" && OUT=kAll_full.json python3 build_master130.py master_splits.json kAll.json
"${SOLIDCRAFT:-solidcraft-cli}" run kAll_full.json --results --json-out oAll.json --save kit_halfA.sc >/dev/null 2>e.txt || { tail -2 e.txt; exit 1; }
python3 - <<'P'
import json
o=json.load(open('oAll.json')); r=o['results'] if isinstance(o,dict) else o
names=[b['name'] for b in r[-1]['bodies']]
print('bodies',len(names),'odd',[n for n in names if '(' in n or n.startswith(('clip','boss','arm','ko','crumb'))])
print('warnings',[(x.get('name'),x.get('warning')) for x in r if isinstance(x,dict) and x.get('warning')])
X=json.load(open('kAll_expect.json'))['expect']; print('clips',X.get('_clips'),'holes',X.get('_holes'),'no-clip sticks',X.get('_reflex_sticks'))
P
"${SOLIDCRAFT:-solidcraft-cli}" run fit.json --in kit_halfA.sc --results --json-out fit_out.json >/dev/null 2>e.txt || { tail -2 e.txt; exit 1; }
python3 - <<'P'
import json,collections
o=json.load(open('fit_out.json')); r=o['results'] if isinstance(o,dict) else o
I,Cl,Ag=r[-3],r[-2],r[-1]; json.dump(Cl,open('clear_raw.json','w'))
print('kit interference',I['count'],[(x['a'],x['b'],round(x['volume_mm3'],3)) for x in I['interferences']],'unchecked',len(I.get('unchecked') or []))
own=sum(1 for x in Ag['interferences'] if x['a'].split()[0]==x['b'] or x['b'].split()[0]==x['a'])
print('kit vs pieces: overlaps',Ag['count'],'own piece',own,'other piece',Ag['count']-own,'unchecked',len(Ag.get('unchecked') or []))
def kind(n): return 'joint' if ' J' in n else 'stick' if ' S' in n else 'panel'
cat=collections.defaultdict(list)
for x in Cl['near']:
    a,b=x['a'],x['b']; same=a.split()[0]==b.split()[0]
    cat[tuple(sorted((kind(a),kind(b))))+('same' if same else 'neighbour',)].append((round(x['distance_mm'],3),a,b))
for k,v in sorted(cat.items()): print(' ',k,len(v),'min',min(v)[0],min(v)[1:])
P
