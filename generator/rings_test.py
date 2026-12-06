import sys,numpy as np,itertools,pickle
sys.path.insert(0,'.'); exec(open('stack_test.py').read().split("for lab,par in")[0])
from pamtagam_generator import DEFAULT
R1,C,L=ring(DEFAULT); a,b=DEFAULT['a'],DEFAULT['b']
# ring axis: line x=a, z=0 (vertical). Hexagon apothem = b, centre-to-centre = 2b
TW={'ESA':'SAM','SAM':'ESA','FLO':'LEX','LEX':'FLO','OMO':'OSO','OSO':'OMO','WEI':'CHI','CHI':'WEI'}
def xform(R,f,swap=False,flip=False):
    out=[]
    for p in R:
        V=np.array([f(v) for v in p['V']]); parts=[np.array([f(v) for v in q]) for q in p['parts']]
        out.append(dict(name=TW[p['name']] if swap else p['name'],V=V,F=[dict(v=fc['v'][::-1]) for fc in p['F']] if flip else p['F'],parts=parts))
    return out
# outer face of pod k=0: plane z=b (normal +z). Neighbour centre at (a, *, 2b)
def shared_lines(RA,RB,plane_n,plane_o,tol=1e-6):
    def segs(R):
        S=[]
        for p in R:
            for fc in p['F']:
                Q=p['V'][fc['v']]
                if np.all(np.abs(Q@plane_n-plane_o)<tol):
                    for k in range(len(Q)): S.append((Q[k],Q[(k+1)%len(Q)]))
        return S
    return segs(RA),segs(RB)
def cover(SA,SB,step=0.3):
    tot=cov=0
    for p,q in SA:
        n=max(2,int(np.linalg.norm(q-p)/step))
        for t in np.linspace(0,1,n):
            x=p+t*(q-p); ok=any(np.linalg.norm(u+np.clip((x-u)@(v-u)/((v-u)@(v-u)),0,1)*(v-u)-x)<1e-4 for u,v in SB)
            cov+=ok; tot+=1
    return cov/tot
n=np.array([0,0,1.]); o=b
cands={
 'translation':lambda v:np.array([v[0],v[1],v[2]+2*b]),
 'mirror across the shared face (twins swap)':lambda v:np.array([v[0],v[1],2*b-v[2]]),
 'translation + rotated 180 deg about vertical':lambda v:np.array([2*a-v[0],v[1],2*b-v[2]+0]) ,
}
res={}
for name,f in cands.items():
    swap='mirror' in name
    RB=xform(R1,f,swap=swap,flip=swap)
    SA,SB=shared_lines(R1,RB,n,o)
    if not SB: print(name,': no faces on the shared plane'); continue
    c1,c2=cover(SA,SB),cover(SB,SA)
    print(f'{name}: lines on shared face {len(SA)} / {len(SB)}, match {100*c1:.0f}% / {100*c2:.0f}%')
    res[name]=RB
# vertical half-shift variants of translation
for dy in (L/2,):
    f=lambda v,dy=dy:np.array([v[0],v[1]+dy,v[2]+2*b]); RB=xform(R1,f); SA,SB=shared_lines(R1,RB,n,o)
    print(f'translation + shifted up {dy:.3f} m: match {100*cover(SA,SB):.0f}% / {100*cover(SB,SA):.0f}%')
pickle.dump(dict(R1=R1,C=C,L=L,a=a,b=b),open('rings_base.pkl','wb'))
