"""Hole rule for the PAMTAGAM generator.
Each hole is stored on a half-A piece face by mean-value coordinates over that face's corners, and each
corner is identified by the set of planes it lies on. Hole positions therefore follow the generator when a, L, b or theta5 change."""
import numpy as np
def vertex_keys(V, planes, tol=1e-6):
    keys=[]
    for p in V:
        keys.append(tuple(sorted(k for k,(n,o) in planes.items() if abs(np.dot(n,p)-o)<tol)))
    return keys
def _frame(P):
    n=np.zeros(3)
    for k in range(len(P)): n+=np.cross(P[k],P[(k+1)%len(P)])
    n/=np.linalg.norm(n); e1=P[1]-P[0]; e1/=np.linalg.norm(e1); e2=np.cross(n,e1); return n,e1,e2
def mvc(poly2, x):
    """mean value coordinates of 2D point x w.r.t. polygon poly2 (k x 2); works for non-convex polygons"""
    d=poly2-x; r=np.linalg.norm(d,axis=1); k=len(poly2)
    if (r<1e-12).any(): w=np.zeros(k); w[np.argmin(r)]=1; return w
    ang=np.zeros(k)
    for i in range(k):
        a,b=d[i],d[(i+1)%k]; ang[i]=np.arctan2(a[0]*b[1]-a[1]*b[0],a@b)
    w=np.array([(np.tan(ang[i-1]/2)+np.tan(ang[i]/2))/r[i] for i in range(k)])
    return w/w.sum()
def encode(point, face_P):
    n,e1,e2=_frame(face_P); o=face_P[0]
    q=np.array([(point-o)@e1,(point-o)@e2]); poly=np.array([[(p-o)@e1,(p-o)@e2] for p in face_P])
    return mvc(poly,q), float((point-o)@n)
def decode(w, face_P):
    return (w[:,None]*face_P).sum(0)
