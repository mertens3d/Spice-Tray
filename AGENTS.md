# SpiceTray Agent Guide

## Purpose and scope
This directory contains the active SpiceTray Fusion 360 Python add-in. It generates a printable
spice-bottle tray/layer. Do not modify `scripts/WoodSpiceTray` or `scripts/SpiceTray_old`.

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
- `src/assembly/` contains half and assembled-layer geometry.
- `src/geometry/` contains lattice, stacking, and handle modules.
- `src/utils/` contains small unit/support helpers.
- `src/assembly/legacy_tray.py` preserves the legacy tray body.

## Units and coordinates
- Store design dimensions in millimeters.
- Convert millimeters to Fusion centimeters only at the API boundary; `Model.val(n)` divides
  by 10 and `wall_sketch`/`point` helpers follow the same convention.
- The tray origin is lower-left. `X` is the assembled/half length, `Y` is width, and `Z` is height.
- Body height is `FLOOR + DEPTH` unless a feature explicitly adds or removes material.
- In assembled mode, the second half is the first half rotated 180 degrees around Z.

## Fusion conventions and pitfalls
- A feature operation can fail without a profile. `Model.extrude` reports missing closed profiles.
- `wall_sketch` and `wall_cut` depend on construction-plane normals; keep normal signs explicit.
- Keep sketches visible only for diagnostics; `extrude` hides successful sketches.
- Fusion requires all sketch profiles to close. Avoid coincident/crossing profiles in a feature.
- Avoid heat-set or bonded fasteners; final connection hardware remains mechanical and reversible.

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
- Default output is one half of one tray layer.
- Four continuous longitudinal swim lanes have no transverse dividers.
- Floor lattice is centered on both half-footprint centerlines before clipping; preserve partial ribs.
- Two halves must be identical and interchangeable by 180-degree rotation.
- The lattice floor must retain a flat printing surface and support-free openings.
- Bottle visualization is optional and must not change solid geometry.
- The current design has no dovetails; historical code remains recoverable through Git.
- Do not alter stacking geometry until vertical space and connection decisions are approved.

## Validation
- Compile all Python modules.
- Check that the assembled width and length match the settings.
- Verify clear compartment dimensions and report significant bottle/compartment conflicts.
- In Fusion, inspect no-profile errors, section views, slicer overhangs, wall/edge interference,
  and the rotated-half seam.
- Physical validation is required for fit, print time, rigidity, floor deflection, and bottle clearances.

## Diagnostics and draft management
- Persistent run log: `logs/SpiceTray.log`.
- The latest log is copied to `logs/SpiceTray.previous.log` before a new run.
- New generated documents are marked with a Fusion `SpiceTray/GeneratedDraft=true` attribute.
- Unsaved marked drafts are offered for closure one at a time.
- Saved designs are never cleanup candidates.
- Fusion blocking API calls cannot be interrupted or force-cancelled.
- Progress cancellation is checked between construction operations.

## Communication with ChatGPT
- Update `docs/DESIGN_STATE.md` and `docs/HANDOFF.md` after each implementation cycle.
- In the handoff, distinguish measured, calculated, proposed, and validated values.
- Ask ChatGPT to resolve dimensions or hardware choices that cannot be derived unambiguously.
