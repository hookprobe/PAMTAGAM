# Alternative research: fewer connector types

**Question:** can PAMTAGAM use fewer joint types and keep the same function and form?
**Method:** the PAMTAGAM geometry (corrected model) was treated as a mathematical object, and each idea was measured by script. Every number below is reproducible from the scripts in this folder.

## Answer
Yes. The panels alone already fix each piece's exact shape: rigid faces joined only at hinged edges make all 4 pieces rigid. So the corners don't need angle-specific joints. **One universal connector type** can replace the 64 corner prints, and the form stays identical because the panels carry it.

| Strategy | Joint parts to print | Form | What changes |
|---|---|---|---|
| Today: one print per corner, twins mirrored | **64** | exact | – |
| Same joints, one standard arm length per shape | **40** | exact | arms equalised; 24 shapes, 16 of them chiral (need a mirror print) |
| Accept ±2° error per joint (stick play) | 38 | ~exact | almost no gain |
| Accept ±5° / ±8° | 20 / 16 | panels must pull it true | sticks bend into place |
| **Universal flexible node** (3 TPU sockets) | **1** | exact, set by the panels | joints flex; panels make it rigid |
| **Hinged panels, no corner joints** | **1** edge clip/hinge type | exact | sticks optional (edge stiffeners) |

![summary](joint_reduction_summary.png)

## Findings
1. **24 corner shapes, not 32.**
   - Each corner is a trihedral (3 edges), fixed by its 3 face angles. In half A, 32 corners make 24 different shapes; for example ESA J03/J04, FLO J01 and OMO J03 are all cube corners.
   - 8 shapes are mirror-symmetric, so the twin uses the same print. 16 are chiral, so the twin needs a mirror print. That gives a floor of 40 parts while joints stay angle-specific. (`classify_joints.py`)
2. **The honeycomb is a crystal lattice.**
   - About 80% of all edges in the 672-piece complex run along 13 directions: vertical, 6 horizontal every 30°, and 6 at 19.47° elevation (arcsin ⅓, the tetrahedral angle).
   - The other 48 directions come only from the two internal cuts P4 and P7 that split a pod into 8 pieces. (`lattice_directions.py`)
3. **Stick axes meet in a point.**
   - At every corner, the 3 stick axes (each 3 mm in from both faces) pass through one point: the point 3 mm inside all three faces (checked to 1e-13 mm).
   - So a joint is really a hub at a point, and only its socket angles differ.
4. **Multi-socket hubs: 9 types cover all 64 corners** (exact set cover over 59 node shapes of the complex plus a 26-socket lattice hub; `hub_cover.py`).
   - At 1:30 these hubs would need sockets that open through the faces, which breaks the flush look. So this is not recommended for the toy.
   - Shared nodes, where neighbouring pieces use one hub, give 24 hub types for the whole complex. That fits a permanent 1:1 build, not separable modules.
5. **Angle tolerance barely helps:** 40 → 38 at ±2°, 20 at ±5°, 16 at ±8°. (`tolerance_and_rigidity.py`)
6. **Rigidity: the key result.**
   - Each piece was modelled with rigid panels (triangulated faces) and hinged edges, and its rigidity matrix was built.
   - ESA, OMO and WEI are convex, so Cauchy's theorem (1813) makes them rigid. FLO is not convex, but its rigidity matrix also has full rank (18 of 18), so it is infinitesimally rigid too.
   - So the panels set the exact angles, and the connectors only have to hold the panels together.
   - The 4 pieces have 20 different edge (dihedral) angles, from 30° to 214.4° (FLO's inner edge). A universal connector has to cover that range.

## Two designs worth prototyping
**A. Universal flexible node (keeps sticks + panels + joints):**
- one printed TPU (flexible) node with 3 short sockets for the 3 mm sticks;
- the existing panels clip onto the sticks as now and pull every corner to its exact angle;
- same look and the same build idea, 1 joint type instead of 64;
- risk: the frame is floppy until the panels are on; the 30° corners need the sockets to bend about 60° away from a neutral node.

**B. Hinged panels (Polydron-style, no corner joints):**
- the panels get edge clips or hinges, one universal type, about 96 edges per pod;
- the sticks become optional edge stiffeners; the pin holes stay;
- risk: the 30° edges (FLO and WEI xa/P2) leave very little room for a hinge on 1.5 mm panels; the 214.4° inner edge on FLO needs the hinge to open past flat.

## Next experiments
1. Prototype node A in TPU at 1:30. Test it on ESA, which has 10 corners including 30°-free ones, then on WEI, which has a 30° edge.
2. Pick hinge geometry B for the full 30°–214.4° range and test whether 1.5 mm panels are enough or the edges need 2 mm.
3. Check that the twins and the complex need no extra types: both A and B are angle-free, so every piece in the 672-piece complex uses the same connector.
4. Keep the current exact box joints as the "premium" or reference kit.

## Files
- `classify_joints.py`: corner shapes and mirror symmetry → `joint_classes.json`
- `lattice_directions.py`: edge directions and nodes of the complex → `lattice.pkl`
- `hub_cover.py`: multi-socket hub set cover (integer program) → `hub_cover.json`
- `tolerance_and_rigidity.py`: tolerance clustering and rigidity matrices → `tolerance_rigidity.json`
- They need `../generator/pamtagam_generator.py`. Run from this folder with `../generator` on the path, or adjust `sys.path`.
