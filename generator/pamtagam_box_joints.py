"""Box joints: like a steel corner connector. Each joint = one square-section arm per edge (section s x s on 90 deg
edges, a parallelogram flush with both faces on other edges), outside faces flush with the piece faces;
a round 3 mm stick comes out of the end of each arm (blind bore along the arm axis)."""
import sys,os,itertools,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pamtagam_generator import build
import manifold3d as m3d
CFG=dict(scale=30,stick=3.0,bore=3.2,section=6.0,depth=6.0,clear=0.6,arm_extra=0.0,segments=32)
TWIN={'ESA':'SAM','FLO':'LEX','OMO':'OSO','WEI':'CHI'}
def rot_to(d):
    z=np.array([0,0,1.]); d=d/np.linalg.norm(d); v=np.cross(z,d); s=np.linalg.norm(v); c=z@d
    if s<1e-12: return np.eye(3) if c>0 else np.diag([1,-1,-1])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K*((1-c)/s**2)
def hullm(P): return m3d.Manifold.hull_points([list(map(float,p)) for p in P])
def piece_kit(sub,c=CFG):
    sc=1000.0/c['scale']; s=sub[0]; V=s['V']*sc; F=s['F']
    solid=None
    for q in s['parts']:
        h=hullm(q*sc); solid=h if solid is None else solid+h
    FN=[]
    for f in F:
        P=V[f['v']]; n=np.zeros(3)
        for k in range(len(P)): n+=np.cross(P[k],P[(k+1)%len(P)])
        FN.append(-n/np.linalg.norm(n))
    E={}
    for fi,f in enumerate(F):
        v=f['v']
        for k in range(len(v)): E.setdefault(tuple(sorted((v[k],v[(k+1)%len(v)]))),[]).append(fi)
    S=c['section']; r=c['bore']/2
    sec={}
    for e,fs in E.items():
        a,b=V[e[0]],V[e[1]]; u=(b-a)/np.linalg.norm(b-a); m1,m2=FN[fs[0]],FN[fs[1]]
        A=np.array([m1,m2,u])
        corners=[np.linalg.solve(A,[al,be,0]) for al,be in ((0,0),(S,0),(S,S),(0,S))]
        centre=np.linalg.solve(A,[S/2,S/2,0])
        sec[e]=(u,corners,centre)
    joints={}
    for i in range(len(V)):
        inc=[e for e in E if i in e]; arms=[]
        for e in inc:
            u,corners,centre=sec[e]; d=u if e[0]==i else -u
            arms.append((d,corners,centre))
        def mind(L0):
            best=1e9
            for (d1,_,c1),(d2,_,c2) in itertools.combinations(arms,2):
                for t1 in np.linspace(L0,L0+c['depth'],7):
                    for t2 in np.linspace(L0,L0+c['depth'],7):
                        best=min(best,np.linalg.norm((V[i]+c1+d1*t1)-(V[i]+c2+d2*t2)))
            return best
        L0=0.0
        while mind(L0)<2*r+c['clear'] and L0<40: L0+=0.25
        L0=max(L0,S*0.5)
        Larm=L0+c['depth']
        body=None
        for d,corners,centre in arms:
            pts=[V[i]+q+d*t for q in corners for t in (-S*2,Larm)]
            arm=hullm(np.array(pts))
            body=arm if body is None else body+arm
        body=body^solid
        for d,corners,centre in arms:
            T=np.c_[rot_to(d),V[i]+centre+d*L0]
            body=body-m3d.Manifold.cylinder(c['depth']+5,r,r,c['segments']).transform(T.tolist())
        joints[i]=dict(man=body,L0=L0,Larm=Larm)
    sticks=[]
    for e,(u,corners,centre) in sec.items():
        p=V[e[0]]+centre; q=V[e[1]]+centre; L=np.linalg.norm(q-p)
        a0=joints[e[0]]['L0']; b0=joints[e[1]]['L0']
        sticks.append(dict(edge=e,a=p+u*a0,b=q-u*b0,length=L-a0-b0,visible=L-joints[e[0]]['Larm']-joints[e[1]]['Larm']))
    return dict(solid=solid,joints=joints,sticks=sticks,V=V)
def to_trimesh(man):
    import trimesh; m=man.to_mesh(); return trimesh.Trimesh(np.asarray(m.vert_properties)[:,:3],np.asarray(m.tri_verts),process=False)
if __name__=='__main__':
    import csv
    M=build(); out=sys.argv[1] if len(sys.argv)>1 else 'box_joints'; os.makedirs(out,exist_ok=True); rows=[]
    for nm in ('ESA','FLO','OMO','WEI'):
        K=piece_kit(M['rect'][nm])
        for i,j in K['joints'].items():
            for piece,mir in ((nm,False),(TWIN[nm],True)):
                man=j['man'].mirror([1,0,0]) if mir else j['man']
                to_trimesh(man).export(os.path.join(out,f'{piece}-J{i+1:02d}.stl'))
        for s_ in K['sticks']: rows.append((nm,TWIN[nm],f'J{s_["edge"][0]+1:02d}-J{s_["edge"][1]+1:02d}',round(s_['length'],1),round(s_['visible'],1)))
        print(nm,'arm lengths',sorted(round(j['Larm'],1) for j in K['joints'].values()),'shortest visible stick %.1f mm'%min(s['visible'] for s in K['sticks']))
    with open(os.path.join(out,'box_stick_cut_list_1to30.csv'),'w',newline='') as f:
        w=csv.writer(f); w.writerow(['piece','twin','stick','cut length mm','visible mm','qty per pod']); [w.writerow(list(r)+[2]) for r in rows]
