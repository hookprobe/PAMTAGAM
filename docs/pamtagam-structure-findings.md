# PAMTAGAM structure: single source of truth (Dec 2026)

The canonical geometry is the PAMTAGAM Pod Generator (`generator/pamtagam_generator.py`, `generator/pamtagam-generator.html`). Every other page and data file is derived from it. The parametric CAD master, the full 672-piece complex and the 1:30 kit are built in SolidCraft (`solidcraft/`). The older Python kit (`legacy-python-kit/`) is superseded by `solidcraft/kit`.

## Decision (6 Dec 2026): correct SolidWorks; use only the corrected values
- SolidWorks as drawn has a 0.074° error in the diagonal.
  - 12 FLO/LEX supports around their shared edge sum to 360.892°.
  - A ring of 6 triangular pods overlaps by 6.5 m³.
- Canonical values:
  - L = 10.8512 m and b = 7.7395 m, from SolidWorks;
  - a = b·tan 30° = 4.4684 m;
  - θ5 = arctan(1/√2) = 35.264°.
- With these, all 34 meaningful edge angles are exact, and no vertex moves more than 28 mm from SolidWorks.
- Magnets dropped (too expensive).

## The model
- Corner frame: x is depth a, y is length L (vertical), z is b.
- Planes:
  - P2 is the diagonal x/a + z/b = 1, exactly 30°.
  - P5 is vertical through the centre, turned θ5.
  - P6 is z = h.
  - P4 is z = p·y + q.
  - P7 is z = r·x + s·y + w.
- Half A:
  - ESA = H ∩ P5− ∩ z≥h ∩ P4−;
  - FLO = H ∩ P5− ∩ (z≤h ∪ P4+). FLO is non-convex: 8 vertices, 6 faces, one inner edge P6/P4 at 214.4°, and L-shaped faces xa and P2;
  - OMO = H ∩ P5+ ∩ P7−;
  - WEI = H ∩ P5+ ∩ P7+.
- Closed form, with k = a·tan θ5 / L = b/(√6·L) and S = √(1 + 38k² + 32k³ + 9k⁴):
  - h = b(S − 1 − 3k²)/(8k);
  - p = −b(3 + 9k + 17k² + 3k³ − (3 + k)S)/(4kL(k² + 4k − 1));
  - q = b(1 + k + 19k² + 3k³ − (1 + k)S)/(4k(k² + 4k − 1));
  - r = b(k² − 4k − 1 + S)/(2a(k² + 4k − 1));
  - s = −q/L;
  - w = b(k² + 12k − 1 − S)/(2(k² + 4k − 1));
  - h = 3.3184 m, P4 at 34.440°.
- Volumes: body 69.59, support 33.33, leg 45.75, wing 38.96 m³; pod 375.269 m³.
- The leg/wing cut P7 meets the diagonal at 89.0°. This is forced by the closure conditions, not an error.
- Sharp edges: FLO and WEI xa/P2 at 30°. There are no other edges under 45°.

## SolidCraft master (SolidCraft 0.56.0)
- **Files:** `solidcraft/master`:
  - PAMTAGAM-master.sc, .step and .stl;
  - pieces/*.stl, one per piece;
  - build_master.py, to rebuild from the CLI.
- **Parameters:** L, b, a = b·tan 30°, t5 = atan(1/√2), then k, S, h, p, q, r, s, w as the closed-form expressions.
- **Construction:**
  - a block a × L × b;
  - P2 through three block vertices;
  - P5, P4 and P4s as planes through dimensioned sketch lines;
  - P6 and P6s as offsets of XY;
  - P7 and P7s through three dimensioned sketch points;
  - 8 split_body steps; FLO and LEX joined into single solids with 6 faces.
- **Verified:** all 8 volumes and bounding boxes match the Python generator to 1e-11 mm for:
  - the canonical values;
  - SolidWorks as drawn (a = 4481.8 mm, t5 = 35.3099°);
  - a 1:30 rescale.
- **CLI notes:**
  - sketch dimensions are unsigned, so dimension a negative coordinate as a positive expression with the point drawn on the correct side;
  - keep reference points off places where a coordinate is exactly 0;
  - split_body keeps the original body's name and puts the new piece on the negative side of a three-point plane's normal (B−A)×(C−A);
  - booleans on faces that coincide exactly are fragile, so let tools stick out 0.01 mm;
  - pass plane points at full precision.

## SolidCraft complex
- **Files:** `solidcraft/complex`: PAMTAGAM-complex.sc, .step, .glb, build_complex.py.
- **Construction:**
  1. triangular pod = half A + mirror across x = a;
  2. ring = 6 × 60° about the axis (a, *, 0);
  3. layer 2 = mirror across y = L;
  4. neighbour ring = +2b along z;
  5. 6 neighbours = circular pattern of that ring.
- **Body names:** "R{ring} L{layer} S{sector} {piece}".
- **Verified:**
  - 672 bodies, total 31,522.615 m³;
  - 0 interferences in SolidCraft;
  - 24 pairs that SolidCraft's boolean misread were cleared with manifold3d;
  - rebuilds at 1:30.

## SolidCraft kit 1:30
- **Files:**
  - `solidcraft/kit`: PAMTAGAM-kit-tripod-1to30.sc and .step, the triangular pod with 8 envelopes + 208 kit parts;
  - `print/stl`: 64 joint STLs and 48 panel STLs;
  - `docs/FIT-REPORT.md`.
- **Per triangular pod:**
  - 64 box joints;
  - 96 sticks, 11.49 m in total, 18.4–217.8 mm seat to seat; cut 0.5 mm short;
  - 48 panels with 278 C-clips and 108 pin holes;
  - twins are exact mirrors.
- **Fit, measured in SolidCraft:**
  - 0 interference among the 208 parts;
  - every part sits inside its own piece only, which implies the fit for the whole complex;
  - sticks seat on both bore bottoms with 0.10 mm radial clearance;
  - panel to joint ≥ 0.24 mm; panel to stick ≥ 0.10 mm; clip 0.15 mm gap with a 0.23 mm snap;
  - mitres meet at 0 gap;
  - 30 coaxial pin pairs per triangular pod.
- **Pin-hole decision:** twins carry the mirror of their partner's holes (54 base holes from FULL.STL).
  - Every hole on an inside contact face of the complex then has a partner: 3,984 pairs across 9,072 holes, and the unpaired ones are all on the outside.
  - The single rectangular toy pod drops to 18 pairs (from the 24 snapped pairs).
- **Changes against the old Python kit:**
  - FLO panels are rebuilt from the real faces; the old version had a hidden panel under the upright and notches at the bend;
  - no clips on FLO S05-08, the inner-corner stick;
  - clips are spaced along each stick (this fixed an ESA clash);
  - keep-outs are grown on all sides and behind each vertex.

## Growth: verified
- **Ring:**
  - 6 FLO/LEX pairs around FLO's edge x = a, z = 0 form the central circle;
  - 48 pieces, a hexagon of side 8.937 m; 0 overlap.
- **Vertical:** each layer is the mirror of the one below, so the twins swap.
- **Sideways:** rings join by translation, centre to centre 2b, every 60°.
- **White house:** 2 bodies from each ring (ESA, SAM, ESA, SAM) on every face two rings share; 3 per ring.
- **Complex (7 rings × 2 layers):** 672 pieces, 893 joint points, 24 white houses.

## Open
1. A test print:
   - bore fit (3.0 stick in 3.2 bore) and clip snap (0.23 mm);
   - the 30° knife edges: under 0.4 mm on 2% of the panel surface and 1.4% of the joint surface, mostly WEI J01/J03 and FLO J02/J03; option: a 0.4 mm flat land;
   - the zero-gap mitres;
   - the shortest stick, ESA S05-06 (6.4 mm visible).
2. Confirm the mirrored-twin hole layout, which favours the complex over the single rectangular pod.
3. Joints shared between neighbouring pieces are separate prints (doubled frame); merged joints are not designed.
4. Still open: printer and material, measured stick diameter, confirmation of the 1:30 scale.
