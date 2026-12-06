# PAMTAGAM kit 1:30: fit report (SolidCraft 0.56.0, 6 Dec 2026)

Built natively in SolidCraft on the parametric master (L = 10851.2 mm / 30, b = 7739.5 mm / 30).
File: PAMTAGAM-kit-tripod-1to30.sc holds the triangular pod with 8 piece envelopes and 208 kit parts.

## Parts per triangular pod
| Part | Count | Spec |
|---|---|---|
| Box joints (printed) | 64 (32 + 32 mirrored twins) | 6 × 6 mm square arms, outer faces flush with the piece; 3.2 mm blind bores, 6 mm deep |
| Sticks (bought, 3 mm) | 96 | Seat-to-seat lengths 18.4–217.8 mm, 11.49 m per pod; see stick_cut_list_1to30.csv |
| Panels (printed) | 48 (24 + 24 mirrored twins) | 1.5 mm, flush with the face, mitred at every outward edge |
| C-clips (part of the panels) | 278 (139 + 139) | 5 mm long, 1.0 mm wall, 0.15 mm gap round the stick, opening 2.77 mm (snap 0.23 mm) |
| Pin holes (in the panels) | 108 (54 + 54) | Ø 3.1 mm, 2.0 mm deep, on a Ø 5.6 mm boss; one 3 × 4 mm pin per pair |

## Fit (all measured in SolidCraft)
- **Interference:** 0 between any two of the 208 kit parts (inspect.interference, all pairs checked).
- **Containment:** every kit part sits inside its own piece and touches no other piece (208 of 208), so kits of neighbouring pieces can only meet flush. Because the complex is made of these pods turned, mirrored and moved, with 0 overlap between pieces, this holds for the whole complex.
- **Stick in joint:** each stick is seated against both bore bottoms (0 gap at the ends), with 0.10 mm radial clearance (3.0 in 3.2).
- **Panel to joint:** at least 0.24 mm everywhere (designed 0.25).
- **Panel to stick:** at least 0.10 mm; the clip bores sit 0.15 mm off the stick.
- **Panel to panel in one piece:** the mitre faces meet exactly (0 gap).
- **Neighbouring pieces:** panels and joints meet flush on the shared faces.
- **Pin holes:**
  - in one triangular pod, 30 hole pairs share an axis exactly (0.0000 mm offset);
  - across the full complex (Python check over 9,072 holes), every hole on an inside contact face has a partner;
  - the 1,104 unpaired holes are all on the outside of the complex.
- **Twins:** each twin is the exact mirror of its partner (joint volume difference 0.0003 mm³), so twin hole layouts are mirrors too.

## Design changes found by building it in SolidCraft
1. **FLO panels rebuilt from the piece's real faces.**
   - The old Python panels hid a panel under FLO's upright and left V-notches at the bend.
   - FLO has one inner (reflex) edge, P6/P4 at 214.4°, and two L-shaped faces (xa, P2), which are now split into convex halves and joined.
2. **No clips on FLO S05-08,** the stick along that inner corner. It sits behind both panels, so its clips would float free.
3. **Clips spaced along each stick:**
   - three clips only where they fit at least 5.5 mm apart, otherwise one per face, otherwise one;
   - this fixed a 4 mm³ clash on ESA's 18.4 mm stick.
4. **Keep-outs grown on all sides and 0.25 mm behind each vertex.** This fixed zero-gap contacts at FLO's inner-corner joints J05 and J08.
5. **Hole layout:** twins mirror their partner (54 base holes from PAMTAGAM-FULL.STL). This pairs every inside contact in the complex. The single rectangular toy pod then pairs 18 holes, where the old snapped layout paired 24.

## Watch at the test print
- **Knife edges at the two 30° edges** (FLO xa/P2 and WEI xa/P2):
  - 2.0% of the panel surface and 1.4% of the joint surface (mostly WEI J01/J03 and FLO J02/J03) is thinner than 0.4 mm;
  - a 0.4 mm nozzle will round these tips;
  - option: a 0.4 mm flat land on those mitres.
- **Zero-gap mitres between panels of one piece:** if they bind, add 0.1 mm per side.
- **Shortest stick (ESA S05-06):** 18.4 mm seat to seat, 6.4 mm visible, one clip.
- **FLO J08:** one bore exits through a 30° face; its long side is 6.58 mm deep.
- **Stick cutting:** cut 0.5 mm under seat-to-seat length (column in the CSV). Bore depth absorbs the slack.
