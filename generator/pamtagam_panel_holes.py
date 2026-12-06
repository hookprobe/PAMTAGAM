"""Holes in the clip-on panels, taken from PAMTAGAM-singlePart.STL (mapped onto the SolidWorks-as-drawn faces,
stored as mean-value coordinates of each face's corners, then placed on the corrected faces)."""
import sys,os,pickle,json,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pamtagam_generator import build,SOLIDWORKS
from holes_lib import encode,decode
import manifold3d as m3d
import pamtagam_box_joints as BJ
from pamtagam_clip_panels import build_piece,CC
HC=dict(dia=3.1,depth=2.0,boss_d=5.6)
POL={'ESA':'+','OSO':'+','WEI':'+','LEX':'+','SAM':'-','OMO':'-','CHI':'-','FLO':'-'}
def hole_rules(mapped='mapped.pkl'):
    H=pickle.load(open(mapped,'rb'))['holes']; Msw=build(**SOLIDWORKS); rules=[]
    for h in H:
        sub=Msw['rect'][h['piece']][0]; f=[f for f in sub['F'] if f['plane']==h['face']][0]
        w,_=encode(h['pos'],sub['V'][f['v']]); rules.append(dict(piece=h['piece'],face=h['face'],w=w.tolist(),nverts=len(f['v'])))
    return rules
def place(rules,M=None):
    M=M or build(); out=[]
    for r in rules:
        sub=M['rect'][r['piece']][0]; f=[f for f in sub['F'] if f['plane'].rstrip("'")==r['face'].rstrip("'")][0]
        P=sub['V'][f['v']]; assert len(P)==r['nverts']
        n=np.zeros(3)
        for k in range(len(P)): n+=np.cross(P[k],P[(k+1)%len(P)])
        out.append(dict(r,pos=decode(np.array(r['w']),P),n=n/np.linalg.norm(n)))
    return out
if __name__=='__main__':
    rules=json.load(open(sys.argv[1]))['rules'] if len(sys.argv)>1 else hole_rules()
    if len(sys.argv)<=1: json.dump(rules,open('hole_rules.json','w'),indent=1)
    M=build(); placed=place(rules,M); print('holes',len(placed))
    sc=1000/CC['scale']; TW={'SAM':'ESA','LEX':'FLO','OSO':'OMO','CHI':'WEI'}
    import trimesh
    OUT=sys.argv[2] if len(sys.argv)>2 else 'panels_holes'; os.makedirs(OUT,exist_ok=True); report=[]
    for nm in ('ESA','FLO','OMO','WEI','SAM','LEX','OSO','CHI'):
        base=TW.get(nm,nm); mir=nm in TW
        P=build_piece(base); kit=P['kit']
        J=None
        for j in kit['joints'].values(): J=j['man'] if J is None else J+j['man']
        S=None
        for s_ in kit['sticks']:
            a,b=s_['a'],s_['b']; L=np.linalg.norm(b-a); T=np.c_[BJ.rot_to((b-a)/L),a]
            cyl=m3d.Manifold.cylinder(L,1.6,1.6,24).transform(T.tolist()); S=cyl if S is None else S+cyl
        panels=dict(P['panels'])
        if mir:    # twin pieces sit at the point reflection through the pod centre in the rectangular pod
            c=M['centre']*sc
            def refl(m): return m.mirror([1,0,0]).mirror([0,1,0]).mirror([0,0,1]).translate((2*c).tolist())
            panels={k:refl(v) for k,v in panels.items()}; J=refl(J); S=refl(S)
        all_p=None
        for v in panels.values(): all_p=v if all_p is None else all_p+v
        for h in [x for x in placed if x['piece']==nm]:
            lab=h['face'].rstrip("'"); key=[k for k in panels if k.rstrip("'")==lab]
            p=h['pos']*sc; n=h['n']         # outward normal
            T=np.c_[BJ.rot_to(-n),p]
            hole=m3d.Manifold.cylinder(HC['depth']+0.05,HC['dia']/2,HC['dia']/2,32).transform(T.tolist()).translate((n*0.02).tolist())
            boss=m3d.Manifold.cylinder(HC['depth']+0.3,HC['boss_d']/2,HC['boss_d']/2,32).transform(T.tolist())
            clash_s=(boss^S).volume(); clash_j=(boss^J).volume()
            ok=clash_s<1e-3 and clash_j<1e-3
            if key and ok:
                k=key[0]; panels[k]=(panels[k]+(boss^P['solid'] if not mir else boss))-hole
            report.append(dict(piece=nm,face=lab,ok=bool(ok and key),over_stick=clash_s>1e-3,over_joint=clash_j>1e-3,no_panel=not key))
        for k,v in panels.items():
            m=v.to_mesh(); trimesh.Trimesh(np.asarray(m.vert_properties)[:,:3],np.asarray(m.tri_verts),process=False).export(f'{OUT}/{nm}_panel_{k.rstrip(chr(39))}.stl')
    from collections import Counter
    print('holes placed cleanly',sum(r['ok'] for r in report),'of',len(report),'| over a stick',sum(r['over_stick'] for r in report),'| over a joint',sum(r['over_joint'] for r in report),'| no panel there',sum(r['no_panel'] for r in report))
    for r in report:
        if not r['ok']: print('   ',r)
    json.dump(report,open(f'{OUT}/hole_report.json','w'),indent=1)
