# PAMTAGAM-L14H: fewer joints, the house kept (recommended alternative)

This is the PAMTAGAM block re-cut along the honeycomb lattice with one vertical cut, **z = zc, on both halves**.

| | PAMTAGAM today | L12 | **L14H** |
|---|---|---|---|
| Joint types | 40 | 12 | **14** |
| House (ESA + SAM gable) | yes | **lost** (a plain wedge) | **kept** (convex, 7 faces) |
| White houses where rings meet | 24 | 0 | **24 / 24** |
| Mismatched edges (T-junctions) in ring and complex | 0 | 0 | **0** |
| Shape overlap with today's pieces: ESA / FLO / OMO / WEI | 1 / 1 / 1 / 1 | 0.24 / 0.02 / 0.83 / 0.79 | **0.82 / 0.69 / 0.80 / 0.71** |

![house](house_compare.png)

## Cuts (half A; frame: x = depth a, y = vertical L, z = width b)
- **P2:** diagonal, 30° (as PAMTAGAM).
- **P5:** slant through the centre, 35.26° (as PAMTAGAM).
- **Q:** vertical, z = zc, with zc = 0.6·b = 4.644 m. This is a free knob: anywhere in 0.5–0.7·b keeps 14 joint types, the house and 0 T-junctions. 0.6·b keeps all four pieces closest to today's.
- **Pieces:**
  - ESA = P5− ∩ z ≥ zc (6 faces, 63.2 m³)
  - FLO = P5− ∩ z ≤ zc (5 faces, 39.7 m³)
  - OMO = P5+ ∩ z ≥ zc (6 faces, 56.8 m³)
  - WEI = P5+ ∩ z ≤ zc (5 faces, 27.9 m³)
  - Twins as in PAMTAGAM.

L14 used a second, different cut (z = √3·x) for OMO/WEI. That produced 1,008 mismatched edges in the complex. Using the same cut on both halves removes them.

## Verified
- **Python model** (`l14h_*.py`):
  - watertight, V − E + F = 2; shortest edge 2.68 m, smallest angle 30°;
  - rectangular, triangular and house pods, the ring and the 672-piece complex with 0 overlaps;
  - 0 T-junctions and 0 near misses; 725 joint points (PAMTAGAM 893).
- **SolidCraft 0.56.0** (`solidcraft/`):
  - the master is parametric in L, b, t5 and zc, matches the Python model, and stands upright (L vertical);
  - complex: 672 bodies, 0 interferences across 9,684 pairs; 2 pairs that SolidCraft's boolean misread were re-checked with manifold3d at 0 volume;
  - all exported pieces are watertight;
  - `views/` holds renders made by SolidCraft itself.

## Next
- 14-joint kit on this master, then fit checks.
- Pin-hole layout paired across the complex.
- Your look check on the remaining differences: FLO is now one block instead of an L, and the legs and wings have flat vertical cuts.
