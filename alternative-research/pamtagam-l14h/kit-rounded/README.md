# PAMTAGAM-L14H kit at 1:30: rounded edges (kit A)

This folder holds the build kit for the L14H pieces with every edge rounded.

- **Edge radius:** 10 mm at 1:30, which is 300 mm at full scale (designer's choice, 6 Dec 2026).
- **Built in:** SolidCraft 0.56.0, on top of the parametric L14H master.
- **Files:**
  - `PAMTAGAM-L14H-kitA-pod-1to30.sc`: the triangular pod, with the 8 rounded pieces as envelopes and 184 printed parts plus 84 sticks.
  - `PAMTAGAM-L14H-kitA-halfA-1to30.sc`: half A only, ESA, FLO, OMO and WEI. The twins are mirrors of these.
  - `PAMTAGAM-L14H-kitA-pod-1to30.step`: every part, exact geometry. Slicers that read STEP can use it directly.
  - `print/`: STL of all 184 printed parts (zip), plus the joint, rail and stick lists.

![pod](views/kitA_pod_iso.png)

## How a piece is built
Each piece is a rounded shell 2 mm thick, cut into four kinds of part.

| Part | Per triangular pod | What it is |
|---|---|---|
| Joints (corner caps) | 56, **14 types** (3 of them mirror pairs) | The rounded corner. Three Ø3.2 mm blind bores, 6 mm deep, take the stick ends. Joints of the same type are identical prints. |
| Rails | 84, in **6 profiles** (edge angle 90°, 60°, 120°, 30°, 54.7°, 125.3°) and 31 lengths | The rounded edge. Inside it runs a tube with a Ø3.2 mm bore for the stick, and a 3 mm ledge each side carries the panels. A rail has the same profile along its whole length, so it can be printed or, for volume, extruded and cut to length. |
| Panels | 44 | Flat plates, 2 mm thick, resting on the rail ledges. |
| Sticks | 84 (bought, Ø3 mm) | They pass through the rail and seat in both joints. Total 9.91 m per pod, shortest 62.5 mm. Cut 0.5 mm under the listed length. |

![section](views/kitA_section.png)

**Joint types (J01–J14):** same numbering as `print/joint_catalogue_1to30.csv`. J08/J09, J11/J12 and J13/J14 are mirror pairs.

**Assembly:**
1. For each edge, slide the rail onto its stick.
2. Push the stick ends into the two joints.
3. Close the frame.
4. Press the panels onto the ledges from outside.

## Fit (measured in SolidCraft)
- **Interference:** 0 between any two of the 268 parts in the pod. All pairs were checked, with none left unchecked.
- **Containment:** every part sits inside its own rounded piece and touches no other piece. Neighbouring pieces only meet flush, so this holds across the whole complex.
- **Clearances:**
  - joint to rail 0.15 mm; joint to panel ≥ 0.15 mm;
  - rail ledge to panel 0.10 mm under the panel, with a 0.15 mm side gap;
  - stick in rail bore 0.10 mm radial;
  - stick in joint seated at the bore bottom.
- **Cross-check:** every part matches an independent Python model (manifold3d, rounded pieces built as hulls of spheres) to within 0.4%, the error of the sphere mesh. The Python model also finds 0 overlaps.
- **STL:** all 184 STL parts are watertight.

## Open, for the test print
1. **Panel retention:** for now panels sit on the ledges with a close fit, so use a press fit or a drop of glue. Snap tabs on the ledges come next.
2. **Wall thickness:** the 2 mm skin and the 2.2 mm wall round the stick bore. Check strength and print quality.
3. **The 30° corners:**
   - joints J06 and J11–J14 reach about 50 mm along the edge;
   - so the round corner blend and the strips of both rails fit inside them;
   - this shows as small triangular flaps on the faces.
4. **Pin holes:** not yet placed on the new faces.
5. **Print orientation:** rails print on their side, along the edge; joints print with the round side up.

## Option (not applied): blunt the centre to get 9 joint types
J11–J14 sit on the 30° edge at the ring centre. One flat cut there takes the kit to 9 joint types, but it opens a hexagonal shaft about 3 m across through each ring. See `views/option_blunt_centre_9_joints.png`. It is available in `../l14h_generator.py` as `build(tip=1.5)`.

## Rebuild
`scripts/build.sh` needs SolidCraft CLI 0.56.0, plus Python with numpy, scipy, manifold3d and trimesh. Steps:
- `kitA.py` holds the geometry and the Python cross-check (`python3 kitA.py x --check`);
- `kitA_sc.py` writes the SolidCraft commands;
- `fitgen.py` and `fitreport.py` run the fit checks.
