import os
import json, sys
P = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'params.json')))['commands'][:-1]   # parameter chain
SC = 30
P = [{"command":"parameters.add","params":{"name":"scale","expression":"30","unit":""}}] + P
for c_ in P:
    if c_['params']['name']=='L': c_['params']['expression']='10851.2 mm / scale'
    if c_['params']['name']=='b': c_['params']['expression']='7739.5 mm / scale'
C = list(P)
def cmd(_c, **p): C.append({"command": _c, "params": p})
# block
cmd("solid.box", corner=[0,0,0], length="a", width="L", height="b", body_name="Block", name="Block")
# P2 through three block vertices (follow a, L, b)
cmd("construct.plane.three_points", a={"vertex":[0,0,7739.5/SC]}, b={"vertex":[4468.40/SC,0,0]}, c={"vertex":[0,10851.2/SC,7739.5/SC]}, name="P2")
# P5: vertical plane through centre, line in XY sketch
def pt(sk, xy, hx, vy, pid):
    cmd("sketch.point", point=xy, id=pid)
    cmd("sketch.dimension", entities=["origin", pid], type="horizontal", value=hx)
    cmd("sketch.dimension", entities=["origin", pid], type="vertical", value=vy)
import math
a,L,b=4468.40/SC,10851.2/SC,7739.5/SC; t=math.tan(math.radians(35.2644))
h,p,q,r,s,w=3318.37/SC,0.68574,1783.94/SC,0.60114,-0.1644,5053.38/SC
def line_sketch(name, plane, P0, P1, ex0, ex1, offset=None):
    kw=dict(plane=plane, name=name)
    if offset: kw['offset']=offset
    cmd("sketch.create", **kw)
    pt(name, P0, *ex0, "A"); pt(name, P1, *ex1, "B")
    cmd("sketch.line", points=["A","B"], ids=["ax"])
    cmd("sketch.finish")
    cmd("construct.plane.at_angle", axis={"sketch":name,"curve":"ax"}, angle=0, name=name.replace("Sk",""))
line_sketch("SkP5","XY",[0,L/2-a/2*t],[a,L/2+a/2*t],("0 mm","L/2 - a/2*tan(t5)"),("a","L/2 + a/2*tan(t5)"))
cmd("construct.plane.offset", base="XY", offset="h", name="P6")
cmd("construct.plane.offset", base="XY", offset="b - h", name="P6s")
# P4: z = p*y + q  (YZ sketch: x=+Y, y=+Z)
line_sketch("SkP4","YZ",[0,q],[L,p*L+q],("0 mm","q"),("L","p*L + q"))
# P4s: b - z = p*(L - y) + q  -> z = b - q - p*(L-y)
line_sketch("SkP4s","YZ",[0,b-q-p*L],[L,b-q],("0 mm","q + p*L - b"),("L","b - q"))
# P7: z = r x + s y + w ; points (0,0,w),(a,0,r a + w) in XZ sketch (y=-z); (0,L,sL+w) in YZ sketch
def plane3(name, xz_off, P0, P1, ex0, ex1, yz_off, P2_, ex2):
    sk1, sk2 = "Sk"+name+"a", "Sk"+name+"b"
    kw=dict(plane="XZ", name=sk1)
    if xz_off: kw['offset']=xz_off
    cmd("sketch.create", **kw); pt(sk1,P0,*ex0,"A"); pt(sk1,P1,*ex1,"B"); cmd("sketch.finish")
    kw=dict(plane="YZ", name=sk2)
    if yz_off: kw['offset']=yz_off
    cmd("sketch.create", **kw); pt(sk2,P2_,*ex2,"C"); cmd("sketch.finish")
    cmd("construct.plane.three_points", a={"sketch":sk1,"point":"A"}, b={"sketch":sk1,"point":"B"}, c={"sketch":sk2,"point":"C"}, name=name)
plane3("P7", None, [0,-w],[a,-(r*a+w)], ("0 mm","w"),("a","r*a + w"), None, [L,s*L+w], ("L","s*L + w"))
# P7s: reflection X -> (a,L,b) - X of P7 points (a,0,ra+w)... chosen so no point sits on z=0:
#   (a,0,b-sL-w) and (0,0,b-ra-sL-w) in XZ sketch at y=0 ; (a,L,b-w) in YZ sketch at x=a
plane3("P7s", None, [a,-(b-s*L-w)],[0,-(b-r*a-s*L-w)], ("a","b - s*L - w"),("0 mm","b - r*a - s*L - w"), "a", [L,b-w], ("L","b - w"))
cmd("solid.split_body", body="Block", plane="P2", body_name="HB", name="Split P2")
cmd("solid.split_body", body="Block", plane="P5", body_name="Q2", name="Split P5 A")
cmd("solid.split_body", body="HB", plane="P5", body_name="Q4", name="Split P5 B")
extra = []
for f_ in sys.argv[1:]: extra += json.load(open(f_))
C += extra
cmd("inspect.measure")
json.dump({"commands": C}, open(os.environ.get("OUT","kit.json"),"w"))
