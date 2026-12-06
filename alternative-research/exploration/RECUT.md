
## PAMTAGAM-L: keep the PAMTAGAM pieces and snap P4 and P7 to the lattice (`pamtagam_l.py`, `pamtagam_l2.py`)
- **What stays:** the same cut tree (body, supports, legs, wings; FLO keeps its L-shape where possible), the same outer pod and P5.
- **What changes:** P4 and P7 are turned onto lattice planes, with offsets through lattice anchor points.
- **Size:** 2,860 valid designs. The engine reproduces today's 40 joint types.

| Design | Joint types | Worst piece volume change | P4 | P7 |
|---|---|---|---|---|
| PAMTAGAM today | 40 | – | 55.56° slant | 81.98° slant |
| PAMTAGAM-L19 | 19 | 3.0% | horizontal at y = 4.904 m; P6 moves to z = 3.096 m | vertical, parallel to the hexagon side, through the pod's long edge |
| PAMTAGAM-L17 | 17 | 4.5% | – | – |
| **PAMTAGAM-L14** | **14** | **8.4%** | vertical at z = 4.421 m (= b − h) | vertical, as above |
| (more change) | 13 | 41% | – | – |

![compare](pamtagam_l_compare.png)

- Exact planes and piece vertices are in `pamtagam_l_designs.json`.
- **Still to check before adopting:** the rectangular pod (fine, since the pieces stay inside the half block), the house pod and the white house (these depended on today's corner coincidences), and how the hole layout carries over.
