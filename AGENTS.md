# SpiceTray Agent Guide

## Purpose and scope
This directory contains the active SpiceTray Fusion 360 Python script. V16 Stage 2 is an
exploratory selective-rebuild candidate. Do not modify
`scripts/WoodSpiceTray` or `scripts/SpiceTray_old`.

## Roles
- ChatGPT owns mechanical design requirements and prototype evaluation.
- Coding agents implement, document, and statically validate Fusion geometry.
- The user runs Fusion, slices, prints, measures, and physically tests prototypes.

Do not silently change an approved mechanical requirement. Surface conflicts and unresolved
design decisions in `docs/HANDOFF.md`.

`docs/DESIGN_STATE.md` is the authoritative cumulative mechanical specification. Preserve
unchanged requirements and record all current geometry, rationale and acceptance criteria there.
Handoffs summarize changes and validation; they must not contain unique design requirements.

## Architecture
- `SpiceTray.py` is the preserved Fusion entry point and module loader.
- `SpiceTray.manifest` is the preserved add-in manifest.
- `src/config.py` centralizes millimeter configuration.
- `src/model.py` provides Fusion sketch/extrusion helpers.
- `src/assembly/layer.py` retains V13.6 geometry helpers.
- `src/assembly/modular.py` contains inherited base and panel geometry.
- `src/assembly/names.py` defines the fixed group names; `builders.py` builds one group at a
  time; `rebuild.py` handles selection, ownership, replacement and affected root joints.
- `src/assembly/appearances.py` centralizes group appearances; failed appearance application
  is reported without deleting successfully generated geometry.
- `src/utils/rebuild_dialog.py` opens the selection command in the active design. Restart the
  script manually for each rebuild.
- `src/geometry/` contains lattice, wall-pattern, joint, and profile rules.
- `src/geometry/modular.py` contains pure deterministic panel segmentation, finger-joint,
  Voronoi-opening, and static-clearance calculations.
- `src/utils/` contains small unit/support helpers.
- `src/assembly/legacy_tray.py` preserves the legacy tray body.

## Units and coordinates
- Store design dimensions in millimeters.
- Convert millimeters to Fusion centimeters only at the API boundary; `Model.val(n)` divides
  by 10 and `wall_sketch`/`point` helpers follow the same convention.
- The tray origin is lower-left. `X` is the assembled/half length, `Y` is width, and `Z` is height.
- Body height is `FLOOR + DEPTH` unless a feature explicitly adds or removes material.
- In assembled mode, the second half is the first half rotated 180 degrees around Z.
- V14.0 panel components are modeled flat in their component-local XY plane, then rotated
  into their assembled orientation by the occurrence transform. Keep the local printable
  body flat so selecting/exporting a component does not require reorienting its solid.

## Fusion conventions and pitfalls
- A feature operation can fail without a profile. `Model.extrude` reports missing closed profiles.
- `wall_sketch` and `wall_cut` depend on construction-plane normals; keep normal signs explicit.
- Keep sketches visible only for diagnostics; `extrude` hides successful sketches.
- Fusion requires all sketch profiles to close. Avoid coincident/crossing profiles in a feature.
- The V15 finger, corner and butterfly connections are intended for adhesive retention.

## Geometry workflow
1. Update `src/config.py` dimensions and validation.
2. Generate the body and subtract the bottle cavity.
3. Add perimeter rails, dividers, corner/end reinforcement, lattice, and gussets.
4. Assemble identical halves in `assembled()` or generate one half in `PART='half'`.
5. Run syntax/static checks and inspect a Fusion document only when the Fusion runtime is available.

## Parameter naming
- Use uppercase descriptive names in millimeters, for example `ASSEMBLED_LENGTH`.
- Add `_WIDTH`, `_DEPTH`, `_HEIGHT`, `_THICKNESS`, or `_CLEARANCE` when the name would otherwise
  be ambiguous.
- Never place a mechanical value in multiple modules if it can be centralized in `src/config.py`.
- Derived dimensions must be formulas based on approved settings.

## Mechanical constraints
- Rebuilding is strictly selective by default; do not generate or hide unselected groups.
- Each printable panel is intended to be its own Fusion component; the two base halves reuse one
  identical component with the second occurrence rotated 180 degrees.
- Keep V13.6 `4097024`, V14.0 `dc3f4f5`, V14.2 `b68a6ea` and V15 `d9d366a` recoverable.
- Corner columns are separate printed parts, not fused to the floor. Their keyed feet,
  reduced curved interiors and matching floor sockets need Fusion validation.
- Wall lightening is disabled; functional strap slots and the floor lattice remain.
- Sidewalls and dividers currently share the configurable tangent longitudinal profile.
  Stage 2 endwall tops are lower at divider intersections; leave dividers unchanged until
  Stage 3 approval. Maintain full-height strap reinforcement and low flat center bridges
  at the current section breaks.
- Four continuous longitudinal swim lanes have no transverse dividers.
- The V14.0 floor lattice remains centered on both half-footprint centerlines; preserve the
  existing diamond rib geometry while reducing its depth to 4 mm.
- Two halves must be identical and interchangeable by 180-degree rotation.
- The 46 mm assembled height includes the 4 mm floor, leaving 42 mm of panel height.
- Panel tenons slide down in Z; corner joints are perpendicular rectangular grooves, never
  dovetails. Permanent adhesive is an assembly operation, not modeled geometry.
- Longitudinal side and divider panel joints use separate configurable break fractions;
  the middle section of each wall crosses the base center seam.
- Do not change the 222.25 mm overall width until the tote's usable width is measured.
- The base half currently exceeds the nominal 220 mm printer bed by 2.25 mm in one axis.
- Bottle visualization is optional and must not change solid geometry.
- Butterfly keys and clearance coupons are generated under Joining Hardware; Fusion and
  physical validation remain pending. Load-bearing stacking interfaces remain deferred.
- The approved 15.2 mm foundation uses 1.2 mm shoulders and R5 with a sharp shoulder/arc
  junction; do not silently substitute a tangent blend or alter the overall width.
- Corner coves belong to the separate columns and require matching side/end foundation
  profiles in the current revolution implementation; do not silently overlap floor coves.

## Validation
- Compile all Python modules.
- Check that the assembled width and length match the settings and report tote interference.
- Verify clear compartment dimensions and report significant bottle/compartment conflicts.
- Verify panel breakpoints, tenon/slot alignment, 4 mm opening ligaments, and printer-bed fit
  with pure-Python tests before Fusion generation.
- In Fusion, inspect no-profile errors, section views, slicer overhangs, wall/edge interference,
  panel insertion, receiver alignment, the rotated-half seam, one-solid base halves, and
  bottle/tote clearances.
- Physical validation is required for fit, print time, rigidity, floor deflection, and bottle clearances.

## Diagnostics and draft management
- Persistent run log: `logs/SpiceTray.log`.
- The latest log is copied to `logs/SpiceTray.previous.log` before a new run.
- V14.2 uses the active design and does not create, close, or replace documents.
- A group is eligible for automatic replacement only if it has the SpiceTray ownership
  attribute and no extra occurrences of the group component.
- Fusion blocking API calls cannot be interrupted or force-cancelled.
- Progress cancellation is checked between construction operations.

## Communication with ChatGPT
- Update `docs/DESIGN_STATE.md`, `docs/HANDOFF.md`, and `docs/CHANGELOG.md` after each
  implementation cycle; archive superseded design states in `docs/versions/`.
- In the handoff, distinguish measured, calculated, proposed, and validated values.
- Ask ChatGPT to resolve dimensions or hardware choices that cannot be derived unambiguously.
