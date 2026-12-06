import sys,numpy as np,pickle,itertools
from scipy.spatial import Delaunay,cKDTree,ConvexHull
d=pickle.load(open('rings_base.pkl','rb')); R1,C,L,a,b=d['R1'],d['C'],d['L'],d['a'],d['b']
TW={'ESA':'SAM','SAM':'ESA','FLO':'LEX','LEX':'FLO','OMO':'OSO','OSO':'OMO','WEI':'CHI','CHI':'WEI'}
ax=np.array([a,0,0.])
def rotY(v,th):   # rotate about the ring axis (vertical, through (a,*,0))
    c,s=np.cos(th),np.sin(th); x,y,z=v-ax; return np.array([c*x+s*z,y,-s*x+c*z])+ax
centres=[np.zeros(3)]+[rotY(np.array([a,0,2*b]),np.radians(60*k))-ax for k in range(6)]
pieces=[]
for ri,t in enumerate(centres):
    for layer in (0,1):
        for p in R1:
            V=p['V']+t; parts=[q+t for q in p['parts']]; nm=p['name']
            if layer: V=V*[1,-1,1]+[0,2*L,0]; parts=[q*[1,-1,1]+[0,2*L,0] for q in parts]; nm=TW[nm]
            pieces.append(dict(name=nm,ring=ri,layer=layer,V=V,parts=parts))
print('pieces',len(pieces))
from collections import Counter
print('by type',dict(Counter(p['name'] for p in pieces)))
allV=np.vstack([p['V'] for p in pieces]); lo,hi=allV.min(0),allV.max(0)
rng=np.random.default_rng(0); S=rng.uniform(lo,hi,(600000,3)); cnt=np.zeros(len(S),np.int16)
for p in pieces:
    plo,phi=p['V'].min(0),p['V'].max(0); m=np.all((S>=plo)&(S<=phi),axis=1); idx=np.where(m)[0]
    if not len(idx): continue
    ins=np.zeros(len(idx),bool)
    for q in p['parts']: ins|=Delaunay(q).find_simplex(S[idx])>=0
    cnt[idx]+=ins
bv=np.prod(hi-lo); print('overlap %.3f m3 (sampled), filled %.1f m3, pieces total %.1f m3'%(bv*(cnt>1).mean(),bv*(cnt>0).mean(),sum(sum(ConvexHull(q).volume for q in p['parts']) if p['name'] not in('FLO','LEX') else ConvexHull(p['parts'][0]).volume+ConvexHull(p['parts'][1]).volume for p in pieces)))
# joints: unique corner points and how many pieces share each
P=np.vstack([p['V'] for p in pieces]); owner=np.concatenate([[i]*len(p['V']) for i,p in enumerate(pieces)])
T=cKDTree(P); groups=T.query_ball_point(P,1e-6); seen=set(); share=[]
for g in groups:
    k=tuple(sorted(g))
    if k in seen: continue
    seen.add(k); share.append(len(set(owner[list(k)])))
print('distinct corner points',len(share),'pieces per point',dict(sorted(Counter(share).items())))
# white houses: 4 bodies around each shared-face centre line
wh=0
for i,j in itertools.combinations(range(7),2):
    if abs(np.linalg.norm(centres[i]-centres[j])-2*b)<1e-6: wh+=1
print('shared ring faces per layer',wh,'-> white houses',wh*2)
pickle.dump(dict(pieces=[dict(name=p['name'],ring=p['ring'],layer=p['layer'],V=p['V']) for p in pieces],F={p['name']:None for p in pieces}),open('complex.pkl','wb'))
