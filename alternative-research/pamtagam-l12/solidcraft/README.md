# PAMTAGAM-L12 in SolidCraft (0.56.0)

## Orientation
SolidCraft treats Z as up. The PAMTAGAM frame uses y as the vertical (L), so the master is stood upright as its last step (a 90° turn about X: model y becomes SolidCraft Z). The complex is then grown in that upright frame: ring axis Z, layer mirror on XY at L, neighbouring rings at −Y 2b. Pieces are colour-coded and construction geometry is hidden.

## Master (`PAMTAGAM-L12-master.sc`, .step, .stl, `pieces/`)
- **Parameters:** L, b (with a = b·tan 30°) and t5 = atan(1/√2), all as expressions (`scale` divides L and b).
- **Construction:**
  - one block, a × L × b;
  - P2 through 3 block corners; M (z = √3·x) through 3 block corners, and its point reflection Ms for half B; P5 through a dimensioned sketch line through the centre;
  - 7 split_body steps give 8 pieces.
- **Verified:**
  - every piece is a solid with 5 faces and 6 vertices;
  - volumes and bounding boxes equal the Python model (`../l12_generator.py`) to 1e-11 mm;
  - it rebuilds at 1:30 and with a different slant angle (t5 = 30°), still with 5-faced solids;
  - the exported STLs are watertight, consistently oriented and closed (Euler characteristic 2).

## Complex (`PAMTAGAM-L12-complex.sc`, .step, .glb)
- **Construction:** triangular pod = half A + mirror across x = a; ring = 6 × 60°; layer 2 = mirror across y = L; 7 rings.
- **Size:** 672 bodies, 84 of each piece, 31,522.615 m³.
- **Interference** (SolidCraft `inspect.interference`):
  - 0 interferences across 11,124 intersected pairs;
  - 11 touching pairs that the boolean misread were re-checked with manifold3d, and all share 0 volume.
- **Body names:** "R{ring} L{layer} S{sector} {piece}".

## Rebuild
```
python3 scripts/build_l12_master.py scripts/master_extra.json  # names, colours, upright; writes l12_master.json
solidcraft-cli run l12_master.json --save PAMTAGAM-L12-master.sc --out PAMTAGAM-L12-master.step
cd scripts && SOLIDCRAFT=/path/to/solidcraft-cli bash run_complex.sh && python3 build_l12_complex.py 5 complex_extra.json
solidcraft-cli run full.json --save PAMTAGAM-L12-complex.sc
```
