# PAMTAGAM-L12: the clean lattice re-cut

This is the PAMTAGAM block (a : b : L ≈ 3 : 5.2 : 7.3) re-cut along the honeycomb lattice.
- **12 joint types** (PAMTAGAM has 40).
- **0 mismatched edges** anywhere in the grown structure.
- All solids are watertight.

It replaces L14: L14 had 14 types and 1,008 edge mismatches in the complex (the "noise"); see `../exploration/pamtagam-l14/`.

![overview](l12_overview.png)

## Cuts (half A; frame: x = depth a, y = vertical L, z = width b)
| Plane | Equation | Notes |
|---|---|---|
| P2 | x/a + z/b = 1 | diagonal, 30° (as PAMTAGAM) |
| P5 | slant through the centre, θ5 = atan(1/√2) = 35.26° | as PAMTAGAM; a lattice plane |
| M | z = √3·x | **the median of the 30-60-90 half-pod triangle**: from the right-angle edge (x = a, z = b) to the middle of the diagonal (a/2, b/2) |

M splits the half-pod triangle into an **equilateral triangle** (towards x = a) and a **30-30-120 triangle** (towards x = 0); both belong to the triangular lattice. P5 then splits each prism in two.

**Pieces in half A:** 4 wedges, all convex, each with 5 faces and 6 corners:
- ESA = P5− ∩ equilateral side (56.0 m³)
- FLO = P5− ∩ 30-30-120 side (46.9 m³)
- OMO = P5+ ∩ 30-30-120 side (46.9 m³)
- WEI = P5+ ∩ equilateral side (37.8 m³)

**Twins:** point reflection in the rectangular pod, mirror across x = a in the triangular pod, as in PAMTAGAM.

## Verified
| Check | Result | Script |
|---|---|---|
| Solids | watertight, consistently oriented, V − E + F = 2; shortest edge 3.85 m, smallest angle 30° | `l12_quality.py` |
| Joint types | 12 (48 corners per pod), twins included | `l12_joints.py` |
| Pods | rectangular, triangular and house pod: 8 pieces each, convex, 0 overlaps | `l12_growth.py` |
| Ring | 48 pieces = hexagonal prism, 0 overlaps | `l12_growth.py` |
| Complex | 7 rings × 2 layers = 672 pieces, 0 overlaps; 515 joint points (PAMTAGAM 893) | `l12_growth.py` |
| Noise | 0 T-junctions (a corner lying on a neighbour's edge) in the ring and the complex; 0 near-miss corners | `l12_tj.py`, `l12_quality.py` |
| Compound shapes | 41 kinds of 2–4-piece groups form one convex solid (722 in two rings); PAMTAGAM has 21 (316) | `compounds.py`, `l12_gallery.py` |

![compounds](l12_compounds.png)

## Shape-growth notes
- **The white house changes.** In L12, OMO/OSO cover the faces two rings share, not ESA/SAM. ESA/SAM don't reach those faces, so the 4-body white house no longer forms there.
- **New compound: the crystal.** Where two layers meet, 2 OMO + 2 OSO close into an **8-faced crystal** (187.6 m³, 6 per ring): the L12 counterpart of the white house.
- **Many 4-piece groups are clean 5-faced prisms** of 187.6 m³ (a full half pod) in 4 different piece combinations. These are alternative "bricks" for building.
- **The cut tree has no free knob.** Because one plane M does both splits, L12 has no free parameter: P2, P5 and M are fixed by the lattice.

## Files
- `l12_generator.py`: the model (same API as `pamtagam_generator.build`)
- `l12_joints.py`: joint-type count
- `l12_growth.py`: pods, ring, layers, complex, ring-face groups, joint points
- `l12_quality.py`: watertightness, edge and face sizes, near misses
- `l12_tj.py`: T-junction count
- `compounds.py`: compound catalogue
- `l12_render.py`, `l12_gallery.py`: renders that show outside faces only
- `l12_model.json`: planes, piece vertices and faces, joint-type membership

## Next
1. Rebuild L12 in SolidCraft: a master with P2, P5 and M, then the kit with 12 joint types, then fit checks.
2. A pin-hole layout for the L12 faces, paired across the complex.
3. Decide whether the OMO/OSO crystal becomes the new "white house" in the story and the game.
