"""SolidCraft master for PAMTAGAM-L14H (house kept) (rectangular pod, 8 pieces), fully parametric in L, b (a = b tan30), t5.
Cuts: P2 (diagonal), P5 (35.26 deg slant through the centre), M (z = sqrt3 x: the median of the half-pod triangle) and
its point reflection Ms for half B. All planes pick block corners, so they follow the parameters."""
import json, math, os, sys
OUT = os.environ.get('OUT', 'l14h_master.json'); SC = float(os.environ.get('SCALE', '1'))
C = []
def cmd(_c, **p): C.append({"command": _c, "params": p})
cmd("parameters.add", name="scale", expression=f"{SC:g}", unit="")
cmd("parameters.add", name="L", expression="10851.2 mm / scale")
cmd("parameters.add", name="b", expression="7739.5 mm / scale")
cmd("parameters.add", name="a", expression="b*tan(30 deg)")
cmd("parameters.add", name="t5", expression="atan(1/sqrt(2))")
a, L, b = 4468.40/SC, 10851.2/SC, 7739.5/SC; t = math.tan(math.radians(35.2644))
cmd("solid.box", corner=[0, 0, 0], length="a", width="L", height="b", body_name="Block", name="Block")
V = lambda x, y, z: {"vertex": [x, y, z]}
cmd("construct.plane.three_points", a=V(0, 0, b), b=V(a, 0, 0), c=V(0, L, b), name="P2")
cmd("parameters.add", name="zc", expression="0.6*b")
cmd("construct.plane.offset", base="XY", offset="zc", name="M")          # Q: z = zc (half A)
cmd("construct.plane.offset", base="XY", offset="b - zc", name="Ms")     # its point reflection (half B)
# P5: vertical-in-z slant through the centre (same construction as the PAMTAGAM master)
cmd("sketch.create", plane="XY", name="SkP5")
def pt(xy, hx, vy, pid):
    cmd("sketch.point", point=xy, id=pid)
    cmd("sketch.dimension", entities=["origin", pid], type="horizontal", value=hx)
    cmd("sketch.dimension", entities=["origin", pid], type="vertical", value=vy)
pt([0, L/2 - a/2*t], "0 mm", "L/2 - a/2*tan(t5)", "A"); pt([a, L/2 + a/2*t], "a", "L/2 + a/2*tan(t5)", "B")
cmd("sketch.line", points=["A", "B"], ids=["ax"]); cmd("sketch.finish")
cmd("construct.plane.at_angle", axis={"sketch": "SkP5", "curve": "ax"}, angle=0, name="P5")
cmd("solid.split_body", body="Block", plane="P2", body_name="HB", name="Split P2")
cmd("solid.split_body", body="Block", plane="P5", body_name="Q2", name="Split P5 A")
cmd("solid.split_body", body="HB", plane="P5", body_name="Q4", name="Split P5 B")
cmd("solid.split_body", body="Block", plane="M", body_name="T1", name="Split M front A")
cmd("solid.split_body", body="Q2", plane="M", body_name="T2", name="Split M back A")
cmd("solid.split_body", body="HB", plane="Ms", body_name="T3", name="Split Ms front B")
cmd("solid.split_body", body="Q4", plane="Ms", body_name="T4", name="Split Ms back B")
extra = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else []
C += extra
cmd("inspect.measure")
json.dump({"commands": C}, open(OUT, "w"))
