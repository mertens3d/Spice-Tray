# SpiceTray V14.0 — modular geometry-review handoff

## Status

V13.6 is preserved as commit `4097024` (the previous V13.5 Git baseline remains in its
history). V14.0 is a first modular implementation and static-review candidate only.
A Fusion generation attempt stopped in `perimeter_base()` because its edge selector searched
the nominal wall offset instead of the actual reinforced inner cut boundary. The selector now
uses the measured inset; rerun the model to confirm edge collection and continue runtime
validation. No V14 component has been fully generated, printed or physically tested. The user
reports that V13.6 printed successfully and appeared reasonably strong;
destructive testing was not performed.

## Implemented

- Active `PART='assembled'` dispatch builds two identical 4 mm lattice base halves, the
  second rotated 180 degrees, plus individual sidewall, endwall and divider panel
  components. `PART='stacked'` adds three translated copies.
- Base construction reuses the centered V13.6 diamond-opening generator and R5 perimeter
  and divider foundations. It adds integrated corner columns, perpendicular Z-sliding
  rectangular receiver grooves, and bottom finger slots without raising the floor top.
- Side panels use deterministic, clipped and inset Voronoi-style polygons, configurable
  8 mm bottom/4 mm upper rails, 8 mm bottom tenons, separate 4 mm local strap patches and
  the retained 24 x 6 mm strap slots.
  End panels include 5 mm local divider-receiver areas with 2.7 mm vertical grooves.
  Divider panels retain the V13.6 circular opening coordinates when fully contained within
  a section and absolute Z=27.5/46 swooped ends. End receiver transitions use a configurable
  R0.5 blend.
- Side and divider panel joints have distinct configurable break fractions. Their central
  sections bridge the X=170.325 base seam; the two longitudinal joint sets are staggered.
- Ghost bottles, a ghost tote, `SHOW_EXPLODED`, progress reporting and viewport recentering
  remain available. Components are separate Fusion occurrences for individual export.
- Pure geometry helpers cover segmentation, finger spacing, Voronoi clipping/insets,
  side sweeps, bed fit and static clearance calculations.

## Static findings

- Nominal full-height usable panel height is 42 mm; a 41.275 mm bottle leaves 0.725 mm.
- Three-layer top Z=148.0834 mm against the assumed 155 mm tote interior leaves 6.9166 mm,
  0.9166 mm beyond the nominal 6 mm reserve. This does not validate stacking supports.
- The 222.25 mm tray width exceeds the assumed 215.9 mm tote interior by 6.35 mm total.
  Width was not increased or reduced because the actual tote has not been measured.
- A 170.325 x 222.25 mm base half exceeds the nominal 220 x 220 mm printer bed by 2.25 mm,
  before brim. This is a static fail; do not print as-is.
- Side panel, divider panel and end panel rectangular envelopes fit the nominal bed before
  brim and tongue details.
- No opening percentage or material-volume calculation was made.

## Deviations and unresolved risks

- Divider S-curve geometry is sampled into straight profile segments for the first iteration;
  compare its silhouette against the exact V13.6 arcs in Fusion.
- Longitudinal section ends are butt joints retained by floor tenons and adhesive; there is
  no section-to-section vertical interlock. Butterfly keys are not generated.
- Stacking interfaces/supports are not modeled. Only the vertical pitch/lid clearance is
  calculated.
- Panel insertion order, perpendicular corner-groove alignment, end receiver fit, component
  collision, local reinforcements, one-solid base connectivity and full assembly clearance
  require Fusion inspection.
- The current 220 mm bed and 215.9 mm tote dimensions are assumptions pending measurement.

## Validation evidence

- Pylance reported no syntax errors for the changed V14 Python modules, configuration and
  focused tests before the latest perimeter-selector and rail parameter edits; rerun syntax
  checks after those edits.
- Python tests and `compileall` could not run: no Python interpreter is configured for this
  workspace, and terminal `python` resolves only to the WindowsApps execution-alias stub.
- No Fusion API execution, slicer inspection or V14 physical test has occurred.

## Changed files

`AGENTS.md`, `src/config.py`, `src/assembly/layer.py`, `src/assembly/modular.py`,
`src/geometry/modular.py`, `src/utils/progress.py`, `tests/test_modular_geometry.py`,
`docs/DESIGN_STATE.md`, `docs/HANDOFF.md`, `docs/CHANGELOG.md` and
`docs/versions/V14.0.md`.
