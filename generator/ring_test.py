import sys,numpy as np,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.spatial import Delaunay
sys.path.insert(0,'gen'); from pamtagam_generator import build,SOLIDWORKS,DEFAULT
def reflect(X,n,o): return X-2*np.outer(X@n-o,n)
def run(par):
    M=build(**par); P=M['planes']; a=par['a']
    nA,oA=np.array([1.,0,0]),a
    n2,o2=np.array(P['P2'][0]),P['P2'][1]
    base={'FLO':M['rect']['FLO'][0],'ESA':M['rect']['ESA'][0]}
    copies=[]   # (name, list of convex parts, faces-for-drawing V,F)
    for k in range(6):
        # R^k: alternate reflections xa then P2 applied k times (as composition)
        def T(X,k=k,mir=False):
            Y=X.copy()
            if mir: Y=reflect(Y,nA,oA)
            for _ in range(k): Y=reflect(reflect(Y,nA,oA),n2,o2)
            return Y
        for mir in (False,True):
            for nm,s in base.items():
                name={'FLO':'LEX','ESA':'SAM'}[nm] if mir else nm
                copies.append(dict(name=name,k=k,mir=mir,parts=[T(q,mir=mir) for q in s['parts']],V=T(s['V'],mir=mir),F=s['F']))
    # rotation angle per step and total
    ang=180-np.degrees(np.arccos(np.clip(-nA@n2,-1,1)))
    # overlap: Monte Carlo
    allV=np.vstack([c['V'] for c in copies]); lo,hi=allV.min(0),allV.max(0)
    rng=np.random.default_rng(0); S=rng.uniform(lo,hi,(400000,3)); cnt=np.zeros(len(S),int); who=[]
    for c in copies:
        ins=np.zeros(len(S),bool)
        for q in c['parts']: ins|=Delaunay(q).find_simplex(S)>=0
        cnt+=ins; who.append(ins)
    bv=np.prod(hi-lo); ov=bv*(cnt>1).mean()
    # which copies overlap
    pairs={}
    for i in range(len(copies)):
        for j in range(i+1,len(copies)):
            v=bv*(who[i]&who[j]).mean()
            if v>1e-3: pairs[(copies[i]['name']+str(copies[i]['k']),copies[j]['name']+str(copies[j]['k']))]=v
    return copies,ang,ov,pairs
res={}
for lab,par in (('SolidWorks as drawn',SOLIDWORKS),('corrected',DEFAULT)):
    copies,ang,ov,pairs=run(par); res[lab]=(copies,par)
    print(f'{lab}: supports wedge {ang:.4f} deg, 12 supports = {12*ang:.3f} deg; total overlap {ov:.3f} m3; overlapping pairs: '+(', '.join(f'{a}/{b} {v:.3f} m3' for (a,b),v in pairs.items()) or 'none'))
# figure: top view along the edge (y axis), x-z plane, both models
C={'FLO':'#c99a2e','LEX':'#e8c66a','ESA':'#c1121f','SAM':'#e8838a'}
fig,axs=plt.subplots(1,2,figsize=(16,8),dpi=110)
for ax,(lab,(copies,par)) in zip(axs,res.items()):
    for c in copies:
        V=c['V']
        for f in c['F']:
            Q=V[f['v']][:,[0,2]]
            ax.fill(*np.r_[Q,Q[:1]].T,color=C[c['name']],alpha=0.18,ec=C[c['name']],lw=0.6)
    a=par['a']; ax.plot([a],[0],'k+',ms=14)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(lab,fontsize=14)
fig.subplots_adjust(left=0,right=1,top=0.93,bottom=0,wspace=0.02)
plt.savefig('gen/ring_test.png',dpi=110)
