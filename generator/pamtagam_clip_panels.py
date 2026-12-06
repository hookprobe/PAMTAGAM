"""Clip-on face panels for the PAMTAGAM stick frame (no offsets).
Frame = box joints + 3 mm sticks exactly as pamtagam_box_joints (joint outer faces flush with the piece faces,
stick axis 3 mm in from both faces). Panel = 1.5 mm skin lying in the piece face, flush with the joints,
mitred against its neighbours, cut back around the joints, held by C-clips that snap onto the sticks underneath."""
import sys,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pamtagam_generator import build
import manifold3d as m3d
import pamtagam_box_joints as BJ
CC=dict(scale=30,thick=1.5,joint_gap=0.25,clip_len=5.0,clip_wall=1.0,clip_open=0.9,clip_gap=0.15)
def hullm(P): return m3d.Manifold.hull_points([list(map(float,p)) for p in P])
def keep(man,n,off):
    n=np.asarray(n,float); l=np.linalg.norm(n); return man.trim_by_plane((n/l).tolist(),float(off/l))
def piece_parts(sub,sc): return [hullm(q*sc) for q in sub[0]['parts']]
SKIPPED=[]
def build_piece(nm,c=CC,M0=None):
    SKIPPED.clear()
    M0=M0 or build(); sub=M0['rect'][nm]; sc=1000.0/c['scale']; V=sub[0]['V']*sc
    kit=BJ.piece_kit(sub)                                   # the unchanged frame
    jcfg=dict(BJ.CFG); jcfg['section']=BJ.CFG['section']+2*c['joint_gap']
    keepout=BJ.piece_kit(sub,jcfg)                          # joints grown by the gap: panels are cut back around them
    KO=None
    for j in keepout['joints'].values():
        e=j['man']; KO=e if KO is None else KO+e
    tf=[]
    for f in sub[0]['F']:
        P=V[f['v']]; n=np.zeros(3)
        for k in range(len(P)): n+=np.cross(P[k],P[(k+1)%len(P)])
        m=-n/np.linalg.norm(n); tf.append((m,m@P[0],f['plane'],set(f['v'])))
    solid=None
    for p in piece_parts(sub,sc): solid=p if solid is None else solid+p
    panels={}
    for part in sub[0]['parts']:
        Q=part*sc; pm=hullm(Q)
        from scipy.spatial import ConvexHull
        h=ConvexHull(Q); ext=[]
        for eq in h.equations:
            m=-eq[:3]; o=eq[3]
            lab=[t[2] for t in tf if np.allclose(m,t[0],atol=1e-7) and abs(o-t[1])<1e-5]
            if lab and not any(x[2]==lab[0] for x in ext): ext.append((m,o,lab[0]))
        for m,o,lab in ext:
            p=keep(pm,-m,-(o+c['thick']))
            for m2,o2,l2 in ext:
                if l2!=lab: p=keep(p,m2-m,o2-o)
            panels[lab]=p if lab not in panels else panels[lab]+p
    # clips: for every stick, each of its two faces gets clips; faces alternate positions so clips never meet
    E={}
    for fi,(m,o,lab,vs) in enumerate(tf):
        pass
    sticks=kit['sticks']; r=BJ.CFG['stick']/2
    for s_ in sticks:
        a,b=s_['a'],s_['b']; L=np.linalg.norm(b-a); u=(b-a)/L
        e=s_['edge']; fs=[t for t in tf if e[0] in t[3] and e[1] in t[3]]
        for idx,(m,o,lab,vs) in enumerate(fs):
            if lab not in panels: continue
            ts=[0.3,0.7] if idx==0 else [0.5]
            for t in ts:
                if L<c['clip_len']+2: continue
                ctr=a+u*(t*L)
                ri=r+c['clip_gap']; ro=ri+c['clip_wall']
                R=BJ.rot_to(u); T=np.c_[R,ctr-u*c['clip_len']/2]
                ring=m3d.Manifold.cylinder(c['clip_len'],ro,ro,32).transform(T.tolist())-m3d.Manifold.cylinder(c['clip_len'],ri,ri,32).transform(T.tolist())
                # snap opening on the far side from this panel's face
                ring=keep(ring,-m,-(m@ctr+c['clip_open']))
                # bridge from ring up to the panel underside
                w=[ctr+q for q in (np.cross(u,m)*1.2,-np.cross(u,m)*1.2)]
                br=hullm(np.array([p+u*dz+m*0 for p in w for dz in (-c['clip_len']/2,c['clip_len']/2)]+[p+u*dz-m*(m@ctr-o) for p in w for dz in (-c['clip_len']/2,c['clip_len']/2)]))
                br=br-m3d.Manifold.cylinder(c['clip_len']+2,ri,ri,32).transform(np.c_[R,ctr-u*(c['clip_len']/2+1)].tolist())
                clip=(ring+br)
                # stay out of every other face's panel zone and inside the piece
                for m2,o2,l2,_ in fs:          # only the other face that meets at this stick can reach the clip
                    if l2!=lab: clip=keep(clip,m2,o2+c['thick']+0.2)
                clip=clip^solid
                before=panels[lab].volume(); merged=panels[lab]+clip
                if clip.volume()>0 and merged.volume()>=before-1e-6:
                    panels[lab]=merged
                else:
                    SKIPPED.append((lab,round(float(t),2)))
    for lab in list(panels): panels[lab]=panels[lab]-KO
    # hard guarantees: no panel touches a joint or a stick (stick + 0.1 mm), and panels never overlap each other
    J=None
    for j in kit['joints'].values(): J=j['man'] if J is None else J+j['man']
    S=None
    for s_ in kit['sticks']:
        a,b=s_['a'],s_['b']; L=np.linalg.norm(b-a); T=np.c_[BJ.rot_to((b-a)/L),a]
        cyl=m3d.Manifold.cylinder(L,BJ.CFG['stick']/2+0.1,BJ.CFG['stick']/2+0.1,24).transform(T.tolist()); S=cyl if S is None else S+cyl
    labs=list(panels); done=None
    for lab in labs:
        q=panels[lab]-J-S
        if done is not None: q=q-done
        panels[lab]=q; done=q if done is None else done+q
    return dict(kit=kit,panels=panels,solid=solid,skipped=list(SKIPPED))
if __name__=='__main__':
    import trimesh
    for nm in ('ESA','FLO','OMO','WEI'):
        P=build_piece(nm); kit=P['kit']
        J=None
        for j in kit['joints'].values(): J=j['man'] if J is None else J+j['man']
        S=None
        for s_ in kit['sticks']:
            a,b=s_['a'],s_['b']; L=np.linalg.norm(b-a); T=np.c_[BJ.rot_to((b-a)/L),a]
            cyl=m3d.Manifold.cylinder(L,1.5,1.5,24).transform(T.tolist()); S=cyl if S is None else S+cyl
        pv={k:v for k,v in P['panels'].items()}
        pj=sum((v^J).volume() for v in pv.values()); ps=sum((v^S).volume() for v in pv.values())
        po=0; ks=list(pv)
        for i in range(len(ks)):
            for k in range(i+1,len(ks)): po+=(pv[ks[i]]^pv[ks[k]]).volume()
        print(f"{nm}: panel volumes {[round(v.volume()) for v in pv.values()]}, clips skipped {P['skipped']}")
        print(f"{nm}: {len(pv)} panels; panel/joint overlap {pj:.3f} mm3, panel/stick overlap {ps:.3f} mm3, panel/panel overlap {po:.3f} mm3")
