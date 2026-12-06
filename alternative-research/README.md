# Alternative research: fewer joint types

**Decision (6 Dec 2026):** re-cut the PAMTAGAM block along the honeycomb lattice.

| Folder | Design | Joint types | House | Mismatched edges |
|---|---|---|---|---|
| `pamtagam-l14h/` | **L14H, recommended.** One vertical cut at z = 0.6·b on both halves | 14 | **kept**, plus 24/24 white houses | 0 |
| `pamtagam-l12/` | L12: the median cut z = √3·x. Fewest joints, but ESA/FLO change completely | 12 | **lost** | 0 |
| `exploration/pamtagam-l14/` | L14: replaced (contact faces don't line up) | 14 | kept | 1,008 |
| `exploration/` | Earlier work: connector analysis (`README-connectors.md`) and the re-cut searches (`RECUT.md`) | | | |

Both current designs have a Python model and a SolidCraft master and complex, stood upright with L vertical.
The scripts need `../../generator` (PAMTAGAM generator) and Python with numpy, scipy, trimesh and matplotlib.
