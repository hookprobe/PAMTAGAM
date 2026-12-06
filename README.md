# crystallum-reticulatum: PAMTAGAM

PAMTAGAM has 8 pieces in twin pairs: ESA/SAM (body), OSO/OMO (legs), CHI/WEI (wings) and FLO/LEX (supports). Together they tile space as a honeycomb of homes and apartment complexes. This repository holds:

- the exact mathematical model;
- the parametric CAD in SolidCraft;
- the 672-piece complex;
- a 1:30 build kit of printed joints, 3 mm sticks and clip-on panels, checked for fit.

The full record of decisions and measurements is `docs/pamtagam-structure-findings.md`.

## Key decisions
- **Corrected geometry.** The model uses the corrected values L = 10.8512 m, b = 7.7395 m, a = b·tan 30°, θ5 = atan(1/√2). As drawn, SolidWorks is 0.074° off, so a full honeycomb overlaps; with the corrected values all angles close exactly.
- **Growth rules:**
  - ring: 6 triangular pods around the FLO/LEX edge (48 pieces);
  - next layer: the mirror of the one below, so twins swap;
  - next ring: a shift of 2b, every 60°;
  - white houses form where two rings meet.
- **Kit:**
  - square box joints flush with the piece faces;
  - 3 mm sticks in 3.2 mm blind bores;
  - 1.5 mm mitred panels that clip onto the sticks;
  - Ø3.1 pin holes;
  - no magnets.
- **Pin holes:** twin pieces carry the mirror of their partner's holes, so every inside contact face of the complex has matching pins.

## Layout
| Folder | Contents |
|---|---|
| `generator/` | Python generator with the closed-form solution, the growth tests (ring, stack, complex), hole rules and pairing, the kit generator `kitgen.py`, and the HTML generator and ring viewers |
| `solidcraft/master/` | Parametric master: `.sc`, `.step`, `.stl`, one STL per piece, and the CLI build script |
| `solidcraft/complex/` | 7 rings × 2 layers = 672 pieces: `.sc`, `.step`, `.glb`, and the interference report |
| `solidcraft/kit/` | 1:30 kit for a triangular pod: 8 envelopes + 208 parts (`.sc`, `.step`), the cut list and build scripts |
| `print/stl/` | Printable parts: 64 joints and 48 panels for one triangular pod, plus the stick cut list |
| `docs/` | Findings (source of truth), fit report, SolidCraft CLI notes, connector notes |
| `legacy-python-kit/` | The earlier Python-built kit, superseded by `solidcraft/kit` |

## Verification summary
- **Master:** matches the Python generator to 1e-11 mm. It rebuilds for the canonical values, the SolidWorks values and a 1:30 rescale.
- **Complex:** 672 bodies, 31,522.615 m³, 0 interferences.
- **Kit:** 0 interference among the 208 parts, and every part sits inside its own piece. Clearances: stick in bore 0.10 mm, panel to joint ≥ 0.24 mm, panel to stick ≥ 0.10 mm, clip snap 0.23 mm. 30 coaxial pin pairs per triangular pod.

## Rebuilding
You need SolidCraft CLI 0.56.0, plus Python 3 with numpy, scipy, manifold3d, shapely and trimesh.

```
# master (full scale, parametric)
python3 solidcraft/master/build_master.py solidcraft/master/master_splits.json      # writes master.json in the current folder
solidcraft-cli run master.json --save PAMTAGAM-master.sc --out PAMTAGAM-master.step
solidcraft-cli run --in solidcraft/master/PAMTAGAM-master.sc --param "t5=35.3099 deg" --out test.step

# 1:30 kit (two passes: the first finds the crumbs left by the clearance cuts, the second is the final build + fit checks)
SOLIDCRAFT=/path/to/solidcraft-cli bash solidcraft/kit/scripts/kit_fullbuild.sh
```

## Open items
- **Test print:** bore and clip fit, the knife edges at the 30° edges, the zero-gap mitres, and the shortest stick (ESA S05-06).
- **Still to settle:** printer and material, measured stick diameter, and confirmation of the 1:30 scale.
