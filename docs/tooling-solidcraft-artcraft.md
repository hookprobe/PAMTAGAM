# PAMTAGAM: SolidCraft connector work, aligned with the other session (5 Dec 2026)

Read alongside `pamtagam-structure-findings.md` (the measured findings, which are the source of truth).

## From the other session (adopted here)
- Polarity confirmed: + = ESA, OSO, WEI, LEX; − = SAM, OMO, CHI, FLO. Pins are 3×4 mm; hole depths are confirmed.
- At 1:1 (SolidWorks), the 8 frames fill a rectangular block of 4.50 × 10.85 × 7.74 m in 200 × 200 timber (toy to house about 1:161). The toy and Blender towers use the gabled arrangement instead. Open question: which is the home pod?
- Connector concept (System Map): one connector per corner block of the smaller face. + carries the spigot, − the receiver. A vertical self-guiding conical spigot, lowered by crane. Lock and release. Gasket.
- Weight: 1.2–5.6 t per module, so cranes do the lifting and drones only carry small units. About 1–2 t per connector, which needs an engineer.

## Shared walls at 1:1, measured from DISCOVERY/part3-solidworks/pamtagam_house_1to1_frames.json
- About 35.5° from horizontal: ESA–OSO, FLO–CHI, SAM–OMO, LEX–WEI. These contacts exist only in the block, not in the toy pod.
- 55.1° plus a horizontal ledge of about 2.0 × 0.5 m: body–supports (ESA–FLO, SAM–LEX). The toy has 55.5°.
- Vertical: ESA–WEI, CHI–SAM, OSO–LEX, FLO–OMO. 82.4°: OSO–CHI, OMO–WEI.
- The rest are only small node-to-node touches (about 0.6 × 0.4 m).

## Connector files (CONNECTOR-solidcraft/, SolidCraft .sc with adjustable settings)
- `-35deg.sc`: the four house walls at 35.5°. It reproduces connector2.py within 0.001%.
- `-55deg.sc`: the body–supports walls at both scales.
- The body sits below the supports. ESA(+) has the spigot pointing up; LEX(+) has it pointing down. The same bodies turned 180° about Y cover both, so no new geometry is needed.
- A 160 mm funnel mouth is tight in a 200 mm joint block, so reduce `cap` or `R` there.

## Next
1. Bracket or docking-member connector for the vertical and 82.4° walls. The 2.0 × 0.5 m horizontal ledge on body–supports is a natural docking face.
2. Add the cam or bolt lock to the .sc part.
3. Once the master geometry is decided and the joint catalogue is done: import the frames and place connectors at the corner blocks.
4. Engineer check for loads.

## Tooling
- SolidCraft is on Andrei's Mac. The headless CLI imports STEP/IGES, so no SolidWorks licence is needed.
- ArtCraft (getartcraft.com) makes visuals only and is optional.
