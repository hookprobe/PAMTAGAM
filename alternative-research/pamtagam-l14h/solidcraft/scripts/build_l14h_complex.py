# Upright frame: ring axis Z, layer mirror XY at L, neighbour ring at -Y 2b (the master is stood up: model y -> SolidCraft Z)
import json, sys
M = json.load(open('l14h_master.json'))['commands'][:-1]   # master without final measure
C = list(M)
def cmd(_c, **p): C.append({"command": _c, "params": p})
stage = int(sys.argv[1]) if len(sys.argv) > 1 else 9
A = ["ESA","FLO","OMO","WEI"]; TW = dict(ESA="SAM",FLO="LEX",OMO="OSO",WEI="CHI")
# triangular pod: half A + its mirror across x = a
for n in ["SAM","LEX","OSO","CHI"]: cmd("body.rename", body=n, name="rect "+n)
cmd("solid.remove", bodies=["rect SAM","rect LEX","rect OSO","rect CHI"], name="Drop rect half B")
cmd("construct.plane.offset", base="YZ", offset="a", name="Xa")
cmd("solid.mirror", bodies=A, plane="Xa", name="Tri pod mirror")
for n in A: cmd("body.rename", body=n+" (2)", name=TW[n])
POD = A + [TW[n] for n in A]
if stage >= 2:
    cmd("solid.pattern.circular", bodies=POD, axis={"origin":["a",0,0],"dir":[0,0,1]}, count=6, name="Ring 6 pods")
RING = POD + [f"{n} ({k})" for n in POD for k in range(2,7)]
if stage >= 3:
    cmd("construct.plane.offset", base="XY", offset="L", name="YL")
    cmd("solid.mirror", bodies=RING, plane="YL", name="Layer 2 mirror")
if stage >= 4:
    LAYER2 = json.load(open("layer2_names.json")) if __import__("os").path.exists("layer2_names.json") else []
    cmd("solid.pattern.rectangular", bodies=RING+LAYER2, dir1=[0,-1,0], count1=2, spacing1="2*b", name="Neighbour ring")
if stage >= 5:
    NB = json.load(open("nb_names.json"))
    cmd("solid.pattern.circular", bodies=NB, axis={"origin":["a",0,0],"dir":[0,0,1]}, count=6, name="Six neighbour rings")
extra = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else []
C += extra
cmd("inspect.measure")
json.dump({"commands": C}, open("full.json","w"))
