# PAMTAGAM-L14

The PAMTAGAM block (a : b : L ≈ 3 : 5.2 : 7.3) re-cut along the honeycomb lattice. It has **14 joint types where PAMTAGAM has 40**, keeps the same pods and growth, and has fewer joint points in the complex.

![overview](l14_overview.png)

## Cuts (half A, frame x = depth a, y = vertical L, z = width b)
| Plane | Equation | Notes |
|---|---|---|
| P2 | x/a + z/b = 1 | diagonal, 30°; unchanged |
| P5 | slant through the centre, θ5 = atan(1/√2) = 35.26° | unchanged; a lattice plane |
| Q | z = zc, default zc = b − h = 4.421 m | vertical; replaces PAMTAGAM's P4 and P6 |
| R | z = √3·x | vertical, from the block's corner edge to the right-angle edge; replaces P7 |

**Pieces in half A** (all convex):
- ESA = P5− ∩ z ≥ zc (6 faces, 66.8 m³)
- FLO = P5− ∩ z ≤ zc (5 faces, 36.1 m³)
- OMO = P5+ ∩ z ≥ √3x (5 faces, 46.9 m³)
- WEI = P5+ ∩ z ≤ √3x (5 faces, 37.8 m³)

**Twins:** point reflection in the rectangular pod, mirror across x = a in the triangular pod, as in PAMTAGAM.

**`zc` is a free design knob:** anything from 0.40·b to 0.70·b keeps the same 14 joint types and only moves volume between ESA and FLO.

## Verified (`l14_growth.py`)
- **Pods:** rectangular, triangular and house pod, each 8 pieces, 375.269 m³, convex and with 0 overlaps.
- **Ring:** 48 pieces form the hexagonal prism (2,251.615 m³), with 0 overlaps.
- **Complex:** 7 rings × 2 layers = 672 pieces, 31,522.61 m³, with 0 overlaps (2,312 candidate pairs checked exactly).
- **White houses:**
  - on every face two rings share, the 4 ESA/SAM bodies still form one convex solid (24 of 24);
  - OMO/OSO also touch those faces.
- **Joint points:** 767 in the complex, against 893 in PAMTAGAM.

## Files
- `l14_generator.py`: the model, with the same API as `pamtagam_generator.build()` (rect, tri and toy pods)
- `l14_joints.py`: joint-type count (rotation classes, twins included), plus the `zc` sweep
- `l14_growth.py`: pods, ring, layers, complex, white houses and joint points
- `l14_render.py`: draws `l14_overview.png`
- `l14_model.json`: planes, piece vertices and faces, and joint-type membership

## Next
1. Growth exploration: new pod combinations that the lattice cuts allow.
2. Rebuild in SolidCraft (master, then the kit) and rerun the fit checks.
3. New pin-hole layout for the L14 faces.
