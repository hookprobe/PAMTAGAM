# PAMTAGAM game

Browser game built on the L14H pieces. Stage: M1, build-only prototype.

## Open the prototype
Open `game/prototype/index.html` in a browser (it loads three.js from cdnjs, so it needs a connection).
Pick a piece, turn it in 60° steps or flip it, and connect it to a glowing slot. The house (ESA + SAM) starts in place.

## How the pieces reach the game
The piece geometry has one source: `alternative-research/pamtagam-l14h/l14h_generator.py`. Nothing in `game/` is edited by hand except the template and scripts.

    l14h_generator.py + l14h_joints.py
        -> game/scripts/build_manifest.py   -> game/data/pamtagam-l14h-manifest.json
        -> game/scripts/build_prototype.py  -> game/prototype/index.html   (from index.template.html)
        -> game/scripts/test_logic.js       (checks the built page)

## Updating the L14H pieces
1. Change the geometry in the generator (for example `zc`, `tip`, or a cut plane). Do not edit the manifest or `index.html`.
2. Run `bash game/build.sh`.
3. Read the output:
   - `geometry unchanged <hash>` or `GEOMETRY CHANGED <old> -> <new>` with the joints and volumes that moved;
   - the fit table: each piece must fit its own slot and no other;
   - `OK` on the last line. On `FAIL`, the game is not playable with the new pieces: fix the geometry or the game rules before committing.
4. Commit the generator change together with the rebuilt `game/data` and `game/prototype/index.html`.

## What the game relies on
Keep these true, or change the game in the same commit:
- pieces come in mirror twins (`twinOf`), and a twin never fits its partner's slot;
- every piece touches at least one other piece in the pod (`podContacts`), so slots open outward from the house;
- the house pieces are named ESA and SAM;
- each corner has a joint type `Jnn`, and mirror-pair joints carry `mirrorOf`.

Piece names, the number of pieces, the number of joint types and all dimensions may change freely: the game reads them from the manifest. `meta.geometryHash` identifies the geometry a build was made from.

## Manifest fields
- `jointTypes`: id, stick angles, corners per pod, `mirrorOf`.
- `pieceTypes`: vertices (m, 1:1), faces (plane, normal), edges (length, dihedral angle), corners (slot, joint type), volume, mesh path.
- `podContacts`: face-to-face contacts inside one triangular pod. `podExteriorFaces`: the faces left outside.
