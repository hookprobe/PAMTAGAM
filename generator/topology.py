"""Single-line topology of a generated pod: points, lines (shared edges merged), walls (contact polygons)."""
import sys,numpy as np,itertools,json
sys.path.insert(0,'gen'); from pamtagam_generator import build
from shapely.geometry import Polygon
def topo(pod, tol=1e-6):
    P=[]
    def pid(p):
        for i,q in enumerate(P):
            if np.linalg.norm(p-q)<tol: return i
        P.append(p); return len(P)-1
    edges={}   # piece -> list of (i,j)
    faces={}
    for nm,sub in pod.items():
        s=sub[0]; ids=[pid(v) for v in s['V']]; E=set(); FF=[]
        for f in s['F']:
            lp=[ids[k] for k in f['v']]; FF.append((f['plane'],lp))
            for k in range(len(lp)): E.add(tuple(sorted((lp[k],lp[(k+1)%len(lp)]))))
        edges[nm]=E; faces[nm]=FF
    P=np.array(P)
    # split every edge at points lying on it -> elementary segments
    def splitE(i,j):
        a,b=P[i],P[j]; d=b-a; L2=d@d; mids=[]
        for m,p in enumerate(P):
            if m in(i,j): continue
            t=(p-a)@d/L2
            if 1e-9<t<1-1e-9 and np.linalg.norm(a+t*d-p)<tol: mids.append((t,m))
        seq=[i]+[m for t,m in sorted(mids)]+[j]
        return [tuple(sorted((seq[k],seq[k+1]))) for k in range(len(seq)-1)]
    seg={}
    for nm,E in edges.items():
        for i,j in E:
            for sgm in splitE(i,j): seg.setdefault(sgm,set()).add(nm)
    # merge collinear consecutive segments with identical owner sets into lines (a line = maximal straight run with same owners)
    lines=[]
    for (i,j),own in seg.items(): lines.append(dict(a=i,b=j,mods=sorted(own)))
    # points used
    used=sorted({l['a'] for l in lines}|{l['b'] for l in lines})
    # walls: per pair of pieces, coplanar opposite faces -> intersection area
    walls=[]
    names=list(pod)
    for A,B in itertools.combinations(names,2):
        for la,fa in faces[A]:
            Pa=P[fa]; na=np.cross(Pa[1]-Pa[0],Pa[2]-Pa[0]); 
            na=np.zeros(3)
            for k in range(len(Pa)): na+=np.cross(Pa[k],Pa[(k+1)%len(Pa)])
            na/=np.linalg.norm(na); oa=na@Pa[0]
            for lb,fb in faces[B]:
                Pb=P[fb]; nb=np.zeros(3)
                for k in range(len(Pb)): nb+=np.cross(Pb[k],Pb[(k+1)%len(Pb)])
                nb/=np.linalg.norm(nb)
                if na@nb>-1+1e-9 or abs(na@Pb[0]-oa)>tol: continue
                e1=Pa[1]-Pa[0]; e1/=np.linalg.norm(e1); e2=np.cross(na,e1)
                pa=Polygon([((p-Pa[0])@e1,(p-Pa[0])@e2) for p in Pa]); pb=Polygon([((p-Pa[0])@e1,(p-Pa[0])@e2) for p in Pb])
                ar=pa.intersection(pb).area
                if ar>1e-6: walls.append(dict(a=A,b=B,plane=la.rstrip("'"),normal=na,area=ar))
    return P,used,lines,walls
if __name__=='__main__':
    M=build()
    for k in ('rect','tri','toy'):
        P,used,lines,walls=topo(M[k])
        from collections import Counter
        print(k,'points',len(used),'lines',len(lines),'shared by',dict(Counter(len(l['mods']) for l in lines)),'total length %.1f'%sum(np.linalg.norm(P[l['a']]-P[l['b']]) for l in lines),'walls',len(walls),'pairs',len({(w['a'],w['b']) for w in walls}))
