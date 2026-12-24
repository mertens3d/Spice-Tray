# SpiceTray V13.4 — Fusion geometry review handoff

## Status and baseline
V13.4 is implemented for a Fusion visual-review milestone, not printing. The user reports
V13.3.1 ran in Fusion reasonably quickly; this is not a V13.4 runtime validation. The
V13.3.1 tag and the progress-dialog fix at `c7c1cee` remain in Git. Historical reports are
preserved under `docs/versions/`. No replacement attachment or stacking engagement was added.
Default `PART='half'`; `assembled` and `stacked` modes remain available.

## Parameters
All dimensions are mm unless noted. Values are design inputs or calculations, **not
Fusion-verified measurements**.

| Parameter | Value | Basis |
|---|---:|---|
| Assembled length / width | 340.65 / 222.25 | requested |
| Half length | 170.325 | calculated |
| Exterior wall / end wall | 3 / 3 | requested |
| Exterior / inner lower / inner upper corner radius | 10 / 7 / 6 | requested / calculated |
| Corner post protected length | 14 along each wall | implementation |
| Half-tray wall height | 46 | active `FLOOR=0`, `DEPTH=46` |
| Upper rail | z=34..46; 4 total thickness | 12 high; 1 inward thickening |
| Lower wall rail | z=0..7.5; 3 nominal wall thickness | implementation |
| Lane count / nominal clear width | 4 / 52.1875 | requested / calculated |
| Divider thickness / height above floor | 2.5 / 20 | requested |
| Divider base | 12.5 wide, z=0..7.5 | calculated |
| Base fillet radius | 5 | requested |
| Raised end flat / transition | 5 / 30 | requested |
| Raised divider top | z=46; normal top z=27.5 | calculated |
| Floor ribs width / depth / clear perpendicular gap | 3 / 7.5 / 16.5 | requested |
| Floor perpendicular pitch / axis-coordinate pitch | 19.5 / 27.5772 | calculated |
| Wall rib / nominal perpendicular gap | 3 / 16.5 | requested |
| Wall diamond diagonal / horizontal center pitch | 23.3345 / 27.5772 | calculated |
| Mating seam beam per half | 6 long x 222.25 wide x 7.5 deep | requested |
| Strap slot | 24 x 6, radius 2.5 | retained |
| Tote height / lid reserve | 159.125 / 6 | user-provided |
| Layer pitch / number of layers | 51.0417 / 3 | requested |
| Pitch less lattice depth | 43.5417 | calculated, not Fusion-verified |
| Assumed maximum bottle diameter / width | 41.275 | user-provided assumption |

**Height discrepancy:** prior handoffs called the model 48 mm high, but the current V13.3.1
source had `FLOOR=0` and `DEPTH=46`. V13.4 preserves 46 mm rather than silently changing
vertical geometry. Three wall envelopes at pitch 51.0417 reach z=148.0834; 11.0416 mm is
left to the assumed 159.125 mm upper boundary before lids/straps/bottles. This is a
calculation, not confirmation of tote fit.

## Structural geometry
- Rounded exterior body and a concentric inner profile produce a 10 mm exterior vertical
  corner radius, 3 mm nominal wall, and a square seam face. The 14 mm end zones on wall
  openings protect the corner and seam posts. The upper rail uses a concentric 4 mm wall
  profile, including the corners; the uncut lower wall and side base beams form the lower rail.
- Each interior divider has a continuous 12.5 x 7.5 beam, joined to the end wall and seam,
  with a 2.5-thick wall above it and R5 concave fillets. Wall-facing base beams also run at
  the two exterior longitudinal sides, starting at x=10. Geometry includes 0.05 mm overlap
  where required for joins. No openings are intentionally cut into these protected beams.
- Raised divider ends start at the outer end inner face x=3. The flat top at z=46 extends
  to x=8; two tangent circular arcs transition over x=8..38 to z=27.5, the normal divider
  top. They join the end wall and upper rail. No raised feature is added at the mating seam.
- A 6 x 222.25 x 7.5 transverse solid beam spans x=164.325..170.325 at the half seam,
  z=0..7.5. Two rotated identical halves intend a 12 mm total band. No fastener holes,
  notches or dovetails remain in the active layer generation.
- Wall openings are cut first; the top rail, seam beam, divider bases, fillets and raised
  ends are subsequently joined. The centered floor rib families are then clipped to the
  bounded half field and individually joined. A runtime check requires exactly one solid
  body per half; this check has not yet been exercised in Fusion.

## Lattice, symmetry and coverage
- Floor families are defined by `x-cx +/- (y-cy) = k * 19.5 * sqrt(2)`, where
  `cx=170.325/2`, `cy=222.25/2`. Both full families are generated first and each rib polygon
  is clipped to the floor field. Partial boundary ribs are retained; they extend into the
  side/end wall region by 0.05 mm and through the seam beam. The protected beam layout can
  locally alter visible openings after the symmetric pattern is formed.
- Static tests check both rib families against their analytic equations across 5,000
  deterministic sample points plus corner-adjacent points, both mirror axes, clipping to
  the field and the 180-degree seam rib pattern. They do not prove Fusion boolean results or
  a physical connection.
- Estimated underside through-opening area is **19,364.625 mm²**, or **51.236%** of a
  sampled **37,795.0625 mm²** half exterior footprint. This 0.25 mm point-sampling estimate
  includes the perimeter and protected bases; it is not Fusion face area. V13.3.1's
  reported 71.2419% used a different field and algorithm and is not directly comparable.
- Each side-wall lattice has five full diamonds; the end-wall lattice has seven. Diamond
  diagonal 23.3345, area 272.25 mm², and horizontally spaced 27.5772. Gross projected
  opening ratios are approximately 17.37% of a 170.325 x 46 side rectangle and 18.64% of a
  222.25 x 46 end rectangle, excluding corner-rounding and strap-slot adjustments.
  Patterns are centered; full protected end zones are retained rather than cutting partial
  diamonds into posts. Side windows end below z=32.417, while the strap slot is z=35..41.

## Bottle clearance and seam
Nominal lane clearance between vertical walls is 52.1875; actual minimum at the fillet
floor surface is 42.1875. A 41.275-wide centered square has **0.45625 per side** at the
fillets, less than the nominal 5.45625: this is a small tolerance and needs review.
The R5 fillet is not reduced. A centered round bottle has a smaller cross-section at its
bottom, but exact clearance along the curved contact needs a Fusion interference check.
The optional octagon is inscribed in the 41.275 diameter circle and needs the same check.

Straight nominal lane length is 334.65 at the lower end wall and 332.65 between the
4 mm upper rails. With a centered 41.275-wide square envelope in an outer lane, the
rounded upper-rail corner gives a calculated end x limit of about 4.202 per end, hence
332.246 maximum length at that elevation. Raised divider ends remain within the divider
thickness; no seam partition is intended. All these are analytic estimates, not measured
clearances.

## Viewport, visualization and diagnostics
The existing draft prompts, progress and diagnostics are retained. The model calls
`activeViewport.fit()` and `refresh()` plus `adsk.doEvents()` after exterior walls,
perimeter openings, rails/seam, divider bases and final lattice. Fit does not intentionally
change camera orientation. Individual rib operations do not trigger a viewport fit.
Optional visualization has mixed lengths through 133.35 mm and round, square and regular
octagonal envelopes. `PART='stacked'` is a spacing visualization only.

## Volume and connectivity
V13.4 Fusion material volume, V13.3.1 comparison, actual body count, rail joining and seam
flushness are **not available** without executing Fusion. The added runtime solid-body
check will report an error if the half has multiple bodies or is not solid. Inspect the
timeline and diagnostic log if a join fails; no successful Fusion output is claimed.

## Changed files
`src/config.py`, `src/assembly/layer.py`, `src/geometry/lattice.py`,
`src/geometry/floor_pattern.py`, `src/geometry/dividers.py`,
`tests/test_floor_pattern.py`, `tests/test_dividers.py`, `AGENTS.md`,
`docs/DESIGN_STATE.md`, `docs/CHANGELOG.md`, `docs/HANDOFF.md`, and
`docs/versions/V13.4.md`. The entry point and manifest are unchanged.

## Validation and decisions
- Python compileall passed. Pylance syntax checks passed for changed geometry modules.
- Seven focused pure-Python tests passed: analytic full-family coverage, boundary
  clipping, both mirror axes, rotated seam alignment, raised-curve tangency and invalid dimensions.
- Static search found no active dovetail function or dovetail configuration parameters.
- Fusion execution, volume, actual solid count, complete wall-window clearance, viewport
  behavior, contact/assembly interference and physical fit were **not** validated.
- Review the 0.45625 mm square-bottle fillet clearance, 46 versus previously reported 48 mm
  wall height, 17–19% wall open-area ratios, actual tote width, and whether corner posts and
  seam band need further reinforcement. Decide attachment and stacking only after inspection.
- Next step: user runs Fusion, reviews corners, boundary ribs, strap slot, seam and sections,
  and shares any errors/logs. Do not slice or print yet.
