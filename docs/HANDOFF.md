# SpiceTray V13.5 — geometry review handoff

## Status
V13.4 is preserved at Git commit `b6830c4` and was generated and visually reviewed in Fusion
according to the user. V13.5 is a **static-only** implementation pending Fusion execution.
Do not slice or print yet. `DESIGN_STATE.md` is the authoritative cumulative specification;
this handoff summarizes the changes and evidence.

## Changes for review
- A full-depth, continuous U base follows the end and both longitudinal walls. Its inner
  face is 5.05 mm inward of each 3 mm wall, with a 1.95 mm inner plan radius. A Fusion edge
  fillet is intended to create a continuous concave R5 transition around both R10 exterior
  corners, across the end wall and along the sides. The 0.05 mm excess provides CAD margin.
- The 24 x 6 mm, R2.5 strap slot is now present on both sides at X=30, Z=35..41.
- Organic circular patterns replace wall diamonds, the proposed side truss, four uniform
  end circles and elongated divider slots. Each side has eight circles of diameter 9-14 mm;
  each of four independent end lanes has two circles of diameter 9-14 mm; each of the
  three dividers has eight circles of diameter 8-9 mm. Patterns are deterministic and
  symmetrically placed along each half where practical. The exact coordinates are in
  `DESIGN_STATE.md` and `src/config.py`.
- Programmatic checks enforce protected opening fields and 3 mm minimum circle ligaments.
  Divider top rail is at least 3 mm; raised ends, R5 bases and the seam beam remain solid.
  The end-wall circles are confined to their lanes with at least 3 mm beside divider faces.
- The nominal 8-30 mm range is constrained by existing rails and base fillets: the available
  protected side/end field is 15.5 mm high and the protected divider field is 9 mm high.
  Circular tops are not entirely support-free and may require bridge/support review later.
- Floor lattice construction, centered 45-degree patterns, seam beam, visualizations and
  progress/logging remain. The protected base reduces calculated floor-level clear length
  from 334.65 to 324.55 mm between end bases in central lanes. Outer floor-level width is
  42.1375 mm, giving a centered 41.275 mm square envelope only 0.43125 mm per side.
  Rounded corners and fillets change clearance with position and height; CAD review is needed.
- Floor through-opening area is estimated at 49.391% of the sampled footprint at 0.25 mm
  spacing (not Fusion measured). No wall-area or material-volume comparisons were made.

## Validation and risks
- Ten Python unit tests passed; Python compilation and Pylance syntax checks passed.
- Fusion API signatures for the fillet and edge point were checked against the locally
  installed API definitions and Autodesk's fillet example. This does not verify that Fusion
  accepts the selected edges or creates the intended corner transitions. The script raises
  an error if insufficient edges or no fillet feature are returned.
- One solid body per half is checked by the script after construction, but has **not** been
  demonstrated for V13.5. Geometry, bottle envelopes, wall openings, strap fit, rotated
  seam, support behavior and stacking must be visually checked in Fusion.
- If execution fails or stalls, preserve `logs/SpiceTray.log` and the previous log, and share
  the error or last operation. The default remains one printable half; `assembled` and
  `stacked` remain optional inspection modes.

## Files changed
`AGENTS.md`, `src/config.py`, `src/assembly/layer.py`, `src/geometry/lattice.py`,
`src/geometry/floor_pattern.py`, `src/geometry/wall_pattern.py`,
`tests/test_wall_pattern.py`, `docs/DESIGN_STATE.md`, `docs/CHANGELOG.md`,
`docs/HANDOFF.md`, and `docs/versions/V13.5.md`.

## Decisions pending
Review the organic appearance, actual fillet and base connectivity, bottle clearance,
46 mm wall height, actual tote fit, stiffness, and future reversible attachment/stacking.
