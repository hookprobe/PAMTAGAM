import sys,json,numpy as np,itertools
sys.path.insert(0,'gen'); from pamtagam_generator import build; from topology import topo
from scipy.spatial import cKDTree
J=json.load(open('/mnt/user-data/outputs/part3/pamtagam_single_line_model.json'))
OV=np.array([v['pos'] for v in J['vertices']])
M=build(); P,used,lines,walls=topo(M['rect'])
d,idx=cKDTree(OV).query(P)          # new point -> old id
assert d.max()<0.05 and len(set(idx))==len(idx), d.max()
oid={i:int(idx[i]) for i in range(len(P))}
def angs(i,inc):
    U=[]
    for l in inc:
        j=l['b'] if l['a']==i else l['a']; u=P[j]-P[i]; U.append(u/np.linalg.norm(u))
    return sorted({int(round(np.degrees(np.arccos(np.clip(a@b,-1,1))))) for a,b in itertools.combinations(U,2)})
verts=[]
for i in sorted(range(len(P)),key=lambda i:oid[i]):
    inc=[l for l in lines if i in (l['a'],l['b'])]
    mods=sorted({m for l in inc for m in l['mods']})
    verts.append(dict(id=oid[i],pos=[round(float(v),3) for v in P[i]],lines=len(inc),mods=mods,ang=angs(i,inc)))
L=[]
for l in lines:
    a,b=oid[l['a']],oid[l['b']]; pa,pb=(P[l['a']],P[l['b']]) if a<b else (P[l['b']],P[l['a']]); a,b=min(a,b),max(a,b)
    u=(pb-pa)/np.linalg.norm(pb-pa)
    L.append(dict(a=a,b=b,L=round(float(np.linalg.norm(pb-pa)),3),dir=[round(float(x),3)+0.0 for x in u],mods=l['mods']))
L.sort(key=lambda l:(l['a'],l['b']))
# walls
HALF={'ESA':'A','FLO':'A','OMO':'A','WEI':'A','SAM':'B','LEX':'B','OSO':'B','CHI':'B'}
old=json.load(open('/mnt/user-data/outputs/part3/pamtagam_house_joint_catalogue.json')) if False else None
import re
s=open('pamtagam-joints.html').read(); D0=json.loads(re.search(r'const D=(\{.*?\});',s,re.S).group(1))
pins={tuple(sorted((w['a'],w['b']))):w['pins'] for w in D0['walls']}
W=[]
up=np.array([0,1.,0])     # tilt measured with the 10.85 m axis as up, as before
for w in walls:
    pair=tuple(sorted((w['a'],w['b'])))
    kind='inside half '+HALF[w['a']] if HALF[w['a']]==HALF[w['b']] else 'across the halves'
    shared=[l for l in lines if w['a'] in l['mods'] and w['b'] in l['mods'] and abs(w['normal']@P[l['a']]-w['normal']@P[l['a']])<1 ]
    # shared segments lying in this wall's plane
    o=None
    W.append(dict(a=w['a'],b=w['b'],plane=w['plane'],area=round(float(w['area']),2),tilt=round(float(np.degrees(np.arcsin(abs(w['normal']@up)))),1),kind=kind,pins=pins.get(pair,0)))
# shared line count per wall plane
for w,ww in zip(W,walls):
    n=ww['normal']; o=None
    cnt=0
    for l in lines:
        if ww['a'] in l['mods'] and ww['b'] in l['mods']:
            pa,pb=P[l['a']],P[l['b']]
            # plane offset of the wall
            if o is None:
                pass
    w['lines']=sum(1 for l in lines if ww['a'] in l['mods'] and ww['b'] in l['mods'])
W.sort(key=lambda w:(w['kind'],-w['area']))
pinsum=sum(pins.values())
out=dict(verts=verts,lines=L,walls=W)
json.dump(out,open('gen/pagedata.json','w'))
from collections import Counter
print('verts',len(verts),'lines',len(L),Counter(len(l['mods']) for l in L),'total',round(sum(l['L'] for l in L),1))
print('walls',len(W),'pairs',len({(w['a'],w['b']) for w in W}),'pins',pinsum,'pins over pairs present',sum(pins.get(p,0) for p in {tuple(sorted((w['a'],w['b']))) for w in W}))
for w in W: print(w)
print('central line segments',[l for l in L if len(l['mods'])==4])
