import json, numpy as np, pickle
from pamtagam_generator import build
from pamtagam_panel_holes import place
from scipy.spatial import cKDTree
R=json.load(open('hole_rules_full.json')); M=build(); a,L,b=[M['params'][k] for k in 'aLb']
H=place(R['rules'],M)
TW={'ESA':'SAM','FLO':'LEX','OMO':'OSO','WEI':'CHI'}; TWb={**TW,**{v:k for k,v in TW.items()}}
base=[dict(piece=h['piece'],face=h['face'],pos=np.array(h['pos']),n=np.array(h['n']),idx=i) for i,h in enumerate(H) if h['piece'] in TW]
def rotY(P,th):
    c,s=np.cos(th),np.sin(th); X=P-[a,0,0]; return np.c_[c*X[:,0]+s*X[:,2],X[:,1],-s*X[:,0]+c*X[:,2]]+[a,0,0]
# tri pod instances: (piece name, base hole id, transform list)
pod=[(h['piece'],h['idx'],h['pos']) for h in base]+[(TW[h['piece']],h['idx'],np.array([2*a-h['pos'][0],h['pos'][1],h['pos'][2]])) for h in base]
P=np.array([p[2] for p in pod])
centres=[np.zeros(3)]+[rotY(np.array([[a,0,2*b]]),np.radians(60*k))[0]-[a,0,0] for k in range(6)]
recs=[];pts=[]
for ri,t in enumerate(centres):
    for layer in (0,1):
        for k in range(6):
            Q=rotY(P,np.radians(60*k))+t
            if layer: Q=Q*[1,-1,1]+[0,2*L,0]
            for j,(nm,bi,_) in enumerate(pod):
                recs.append(dict(piece=TWb[nm] if layer else nm,inst=(ri,layer,k,nm),base=bi)); pts.append(Q[j])
pts=np.array(pts); T=cKDTree(pts)
def stats(tol):
    pr=[(i,j) for i,j in T.query_pairs(tol) if recs[i]['inst']!=recs[j]['inst']]
    return pr
for tol in (0.003,0.02,0.05,0.1):
    pr=stats(tol); used=set(x for p in pr for x in p)
    print(f'complex: holes {len(pts)}, pairs within {tol*1000:.0f} mm (full scale) {len(pr)}, holes paired {len(used)} ({100*len(used)/len(pts):.0f}%)')
pickle.dump(dict(recs=recs,pts=pts,pod=pod),open('hole_complex.pkl','wb'))
# outward normals, transformed the same way
N0=[h['n'] for h in base]+[np.array([-h['n'][0],h['n'][1],h['n'][2]]) for h in base]
N0=np.array(N0); NN=[]
for ri,t in enumerate(centres):
    for layer in (0,1):
        for k in range(6):
            c,s=np.cos(np.radians(60*k)),np.sin(np.radians(60*k))
            Q=np.c_[c*N0[:,0]+s*N0[:,2],N0[:,1],-s*N0[:,0]+c*N0[:,2]]
            if layer: Q=Q*[1,-1,1]
            NN.append(Q)
NN=np.vstack(NN)
D=[np.array([np.sin(np.radians(60*k)),0,np.cos(np.radians(60*k))]) for k in range(6)]
def inside(p):
    if not (0<p[1]<2*L): return False
    for t in centres:
        c=np.array([a,0,0])+t
        if all((p-c)@d<=b+1e-9 for d in D): return True
    return False
pr=[(i,j) for i,j in T.query_pairs(0.003) if recs[i]['inst']!=recs[j]['inst']]; used=set(x for p in pr for x in p)
un=[i for i in range(len(pts)) if i not in used]
ext=sum(not inside(pts[i]+NN[i]*0.01) for i in un)
print('unpaired',len(un),'on the outside of the complex',ext,'inside (a contact face with no partner)',len(un)-ext)
paired_out=sum(not inside(pts[i]+NN[i]*0.01) for i in used); print('paired holes whose outward side is outside (should be 0):',paired_out)
# per base hole: is each base hole paired in every interior instance?
from collections import defaultdict
bad=defaultdict(int)
for i in un:
    if inside(pts[i]+NN[i]*0.01): bad[(recs[i]['piece'],recs[i]['base'])]+=1
print('interior unpaired by base hole',dict(bad))
pickle.dump(dict(recs=recs,pts=pts,NN=NN,pairs=pr),open('hole_complex.pkl','wb'))
