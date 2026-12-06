"""Fit checks (half A) and the triangular pod (twins mirrored across x = a) for the L14H kit, from kA_expect.json names."""
import json
N = json.load(open('kA_expect.json'))['names']; TW = dict(ESA='SAM', FLO='LEX', OMO='OSO', WEI='CHI')
kit = [b for nm in N for k in ('joints', 'rails', 'panels', 'sticks') for b in N[nm][k]]; P = list(TW)
c = lambda _c, **p: {"command": _c, "params": p}
json.dump({"commands": [c("inspect.interference", bodies=kit, budget_s=900), c("inspect.clearance", bodies=kit, clearance=0.6),
                        c("inspect.interference", bodies=kit, against=P, budget_s=900)]}, open('fit.json', 'w'))
T = [c("body.rename", body=t, name=f"rect {t}") for t in TW.values()]
T.append(c("solid.remove", bodies=[f"rect {t}" for t in TW.values()], name="Drop rect half B"))
T.append(c("construct.plane.offset", base="YZ", offset="a", name="Xa"))
T.append(c("solid.mirror", bodies=P + kit, plane="Xa", name="Twins: mirror across x = a"))
twk = []
for b in P + kit:
    nm = b.split()[0]; new = TW[nm] + b[len(nm):]; T.append(c("body.rename", body=f"{b} (2)", name=new))
    if b not in P: twk.append(new)
T += [c("inspect.measure", bodies=P + list(TW.values())), c("inspect.interference", bodies=kit + twk, budget_s=1500),
      c("inspect.interference", bodies=kit + twk, against=P + list(TW.values()), budget_s=1500)]
json.dump({"commands": T}, open('tripod.json', 'w')); print('kit parts per half', len(kit))
