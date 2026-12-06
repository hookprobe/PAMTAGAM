# Why L14 was replaced
- **Solids:** the L14 pieces are watertight and clean.
- **Growth:** the grown structure was noisy. In 72 places in the ring (1,008 in the complex) a corner of one piece lands partway along a neighbour's edge (a T-junction), so contact faces don't line up one-to-one. PAMTAGAM has 0, because its 6 corner coincidences guarantee it. See `l14_quality.py` and `l14_tj.py`.
- **Fix:** `l14_search.py` searched the two free vertical cuts over lattice planes for 0 T-junctions. The best result uses one median plane z = √3·x for both, which gives PAMTAGAM-L12: 12 joint types and 0 T-junctions (`../../pamtagam-l12`).
