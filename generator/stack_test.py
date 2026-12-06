import sys,numpy as np,itertools
from scipy.spatial import Delaunay,cKDTree
sys.path.insert(0,'gen'); from pamtagam_generator import build,SOLIDWORKS,DEFAULT
def reflect(X,n,o): return X-2*np.outer(X@n-o,n)
def ring(par):
    M=build(**par); P=M['planes']; a=par['a']; nA,oA=np.array([1.,0,0]),a; n2,o2=np.array(P['P2'][0]),P['P2'][1]
    out=[]
    TW={'ESA':'SAM','FLO':'LEX','OMO':'OSO','WEI':'CHI'}
    for k in range(6):
        for mir in (False,True):
            def T(X):
                Y=X.copy()
                if mir: Y=reflect(Y,nA,oA)
                for _ in range(k): Y=reflect(reflect(Y,nA,oA),n2,o2)
                return Y
            for nm in ('ESA','FLO','OMO','WEI'):
                s=M['rect'][nm][0]
                out.append(dict(name=TW[nm] if mir else nm,V=T(s['V']),F=[dict(v=f['v'][::-1] if mir else f['v']) for f in s['F']],parts=[T(q) for q in s['parts']]))
    return out,np.array([a,0,0]),par['L']
def overlap(pieces,n=300000):
    V=np.vstack([p['V'] for p in pieces]); lo,hi=V.min(0),V.max(0); S=np.random.default_rng(0).uniform(lo,hi,(n,3)); c=np.zeros(n,int)
    for p in pieces:
        ins=np.zeros(n,bool)
        for q in p['parts']: ins|=Delaunay(q).find_simplex(S)>=0
        c+=ins
    bv=np.prod(hi-lo); return bv*(c>1).mean(), bv*(c>0).mean()
def face_pattern(pieces,y,tol=1e-6):
    pts=[];segs=[]
    for p in pieces:
        V=p['V']
        for f in p['F']:
            Q=V[f['v']]
            if np.all(np.abs(Q[:,1]-y)<tol):
                for k in range(len(Q)): segs.append((Q[k][[0,2]],Q[(k+1)%len(Q)][[0,2]]))
                pts+=list(Q[:,[0,2]])
    return np.array(pts),segs
def seg_cover(segsA,segsB,step=0.05):
    # fraction of length of segsA lying on some segment of segsB
    tot=0;cov=0
    B=[(np.array(p),np.array(q)) for p,q in segsB]
    for p,q in segsA:
        L=np.linalg.norm(q-p); n=max(2,int(L/step)); ts=np.linspace(0,1,n)
        for t in ts:
            x=p+t*(q-p); ok=False
            for u,v in B:
                d=v-u; l2=d@d; s=np.clip((x-u)@d/l2,0,1)
                if np.linalg.norm(u+s*d-x)<1e-4: ok=True;break
            cov+=ok
        tot+=n
    return cov/tot
for lab,par in (('corrected',DEFAULT),('SolidWorks as drawn',SOLIDWORKS)):
    R1,C,L=ring(par)
    ov,fill=overlap(R1)
    print(f'== {lab}: one ring of 6 triangular pods = {len(R1)} pieces, overlap {ov:.3f} m3, volume {fill:.1f} m3 (6 pods = {6*par["a"]*par["L"]*par["b"]:.1f})')
    if lab!='corrected': continue
    topP,topS=face_pattern(R1,L); botP,botS=face_pattern(R1,0.0)
    print('   top face lines',len(topS),' bottom face lines',len(botS))
    res=[]
    c2=C[[0,2]]
    for flip in (False,True):
        for mir in (False,True):
            for k in range(12):
                th=np.radians(30*k); Rm=np.array([[np.cos(th),-np.sin(th)],[np.sin(th),np.cos(th)]])
                def place2d(P):
                    Q=P-c2
                    if mir: Q=Q*np.array([1,-1])     # mirror in plane through axis
                    if flip: Q=Q*np.array([-1,1])    # flipping upside down about a horizontal axis mirrors the face pattern in plan
                    return Q@Rm.T+c2
                # second ring's bottom face: if not flipped it is ring's y=0 face; if flipped it's ring's y=L face
                Sb=[(place2d(np.array([p]))[0],place2d(np.array([q]))[0]) for p,q in (topS if flip else botS)]
                cov=seg_cover(topS,Sb,0.25); cov2=seg_cover(Sb,topS,0.25)
                res.append((min(cov,cov2),cov,cov2,flip,mir,30*k))
    res.sort(key=lambda r:-r[0])
    for r in res[:8]: print('   stack 2 %s%s turned %3d deg: top lines of ring 1 on ring 2 lines %.0f%%, ring 2 lines on ring 1 %.0f%%'%('flipped, ' if r[3] else '', 'mirrored, ' if r[4] else '', r[5], 100*r[1],100*r[2]))
