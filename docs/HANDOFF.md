# SpiceTray V16 Stage 7 handoff

## Current candidate: Stage 7

Apply to `C:\projects\Spice Tray\scripts\SpiceTray`, not the wood or old repo.
Rebuild all geometry groups once (all checkboxes, in a disposable document).
The divider run changed, so the floor receivers, end panels, walls, bridges and
keys must agree; columns changed height and reveal geometry. After this initial
rebuild, use the existing optional dependency selection for individual refinements.

- The user approved the Stage 6 Voronoi floor; the pattern itself is unchanged.
- New side and end silhouettes, lower corners, 8 inboard stacking lands at
  49.5 mm, 6.5 mm nominal lid reserve for 3 identical layers.
- Replaced end receiver posts with paired through-tenons, R0.30 male /
  R0.50 female, 0.20 mm lateral clearance and 0.10 mm recess. Verify dry-fit.
- One-sided inward side pads, one-sided divider pads, end seat lofts preserve
  a flat bed face. Endwall dish feature is deferred/removed from active builder.
- Rounded wall Voronoi holes default enabled; toggle ENABLE_WALL_LIGHTENING.
  Protected-key/strap/tenon/base/seat areas remain solid.
- Seam reveals are applied after local reinforcement and rounds, selecting
  actual seam edges. Equal-distance 0.25 bevels on butt and visible corner seams.
  Inspect the resulting continuous groove through the pad and over the top;
  existing corner fit gap can widen corner reveals. Fusion topology unverified.
- Split the prior 1,344-line modular assembly into component modules; see
  docs/CODE_MAP.md. Keep all group names and reuse policy. Stage 6 canonical
  design is archived; the new DESIGN_STATE.md is authoritative.
- Static Python: 73/75 tests pass, including 6 new Stage 7 tests. Two pre-existing
  inactive legacy circular-pattern tests still fail. Python compilation passes.
  Fusion runtime execution and AgentZip extension preflight are unavailable
  in this environment; verify in VS Code/Fusion and return logs/screenshots.
- No current stacking locator/anti-slide key. Eight lands are nominal vertical
  bearing surfaces. No tested physical load, assembly sequence or printability.
- Priority inspection: end-wall mortises/tenons, side/center joint reveals,
  rounded openings, corner height, shelf contact and base-finger registration.
  Do not print complete trays yet: 222.25 mm floor bed width and ghost tote
  mismatch need real measurements. Print small representative coupons.

## Prior handoff (historical, not current design authority)

# SpiceTray V16 Stage 6 handoff

## Current candidate: Stage 6

- Apply Stage 6 and rebuild only Floor, leaving dependencies unchecked.
  Inspect both halves, which remain occurrences of one reusable base component.
- New FLOOR_PATTERN setting in src/config.py defaults to "voronoi"; change it
  to "diamond" and rebuild Floor only to return to the exact legacy cutter pattern.
- The new half has 60 true rounded R1 cell openings. The 3 mm minimum rib,
  4 mm floor thickness, existing foundation geometry, finger slots, corner sockets
  and butterfly receivers are all retained. A conservative symmetric 14 mm field
  exclusion leaves additional solid slab at the end and seam. No wall lightening
  or dishing is added in Stage 6.
- Verify the cut produces 60 closed opening profiles, merges to one solid, and
  fits the existing wall panels and butterfly keys. Check that the open cells
  support the smallest bottles. Review visual appearance before printing the floor.
- Static Python compilation and 68/70 tests passed, including all 14 new floor
  tests. Both failures are the same inactive legacy wall perforation tests seen
  before Stage 6. The ellipse/circular wall geometry is not changed.
- Fusion kernel success, slicer fit, print duration, relative strength and long-term
  reliability are not established. Compare physical specimens before choosing the
  final floor pattern. Preserve the log on any failure.

## Historical Stage 5.1 status

- Stage 5.1 refactors only the active selective-rebuild builders; no dimensions,
  tolerances, bottle layout, base lattice or wall-lightening settings were changed.
- Start with Corner Columns alone, verify four corners, two manufacturing definitions
  with two occurrences each, each containing one solid. Check coves and key positions.
- Then rebuild Sidewalls, Swim Lane Walls, End Walls, Center Bridging Panels,
  Joining Hardware, Floor and optionally Bottles. Verify the 15-definition,
  37-print per-layer schedule in DESIGN_STATE.md. Inspect actual opposite-side
  top-edge rounds, tenon seating and key fit. Coupon subgroup remains hidden by default.
- Handed parts use a native BRep mirror in a separately exportable component; the
  temporary copied seed is removed. Regenerate the group to propagate master edits.
  There is no live associative external reference. This is deliberate so rebuilding
  any one group does not depend on the rest of the assembly.
- Static validation: 54 of 56 tests pass (including 13 new component-reuse tests).
  The two failing legacy perforation tests already failed on the supplied baseline.
  The old divider-pad test was updated to mock the Stage 5 seam reveal.
  Fusion solid construction, print orientation and real-world strength remain pending.
- The user subsequently reported a much faster rebuild and approved Stage 6.

## Historical Stage 2 status

V15.1 is preserved in Git at `c131541`, and V15 at `d9d366a`.
`docs/DESIGN_STATE.md` is the current authoritative specification. The previous state is
archived in `docs/versions/V15.1-design-state.md`. Do not print full-size parts yet.

Stage 1 reverses the corner-cove revolution direction: -90 degrees at Y=0, +90 at the
opposite primary column. Floor and wall builders and all joint dimensions remain unchanged.
Fusion completed a Corner Columns-only rebuild; the supplied close-up and user review
show the malformed sweep substantially improved. The user considers the immediate defect
fixed but expects later refinement. No new organic column surfacing was added beyond the
corrected cove.

Stage 2 adds an endwall swoop, R2 receiver-root blends, R0.8 selected interior top rounds
and four individually bounded, optional exterior dish lofts per panel. The exterior
bed-facing top edge and receiver-adjacent top regions remain sharp to protect interfaces.
The user built only End Walls in Fusion and confirmed automatic root activation. Supplied
images show the new swoop and receiver transitions but also visible oval dish outlines
and seam lines; their visual acceptability and boundary tangency need review. The existing
divider ends remain temporarily higher than the endwall. Stop for explicit approval
before Stage 3.

V15.1 adds six individually selectable divider butterfly keys and matching mortises,
reduces side reinforcement to 4 mm total, adds symmetric 3.5 mm divider reinforcement,
and creates wall-joint coupons using the same joint generator. Four floor and four side
keys remain. A revolved R5 corner cove is joined to each column, with floor foundations
ending at the column boundaries. Existing selective rebuilds, appearances and defaults
remain in place.

## Limitations and evidence

- 31 focused Python/mocked tests pass; compilation and Pylance syntax checks pass.
  The earlier V15 full suite had two pre-existing legacy wall-pattern errors; the
  full suite was not rerun for V15.1.
- A V15.1 all-groups Fusion run logged completion of the floor, columns, sidewalls,
  end walls, divider sections, bridges, bottles and tote. Joining Hardware failed while
  constructing a sidewall coupon: no pad blend edges were found. The coupon subgroup was
  hidden during construction, a possible cause. It is now hidden only after construction;
  this change requires a Fusion retry.
- A nested active component was suspected to cause ghosting in the earlier all-groups run.
  The user confirmed root activation during the Stage 2 rebuild.
- One rebuilt corner was visually reviewed; all-corner continuity, section/interference
  checks, groove trimming, butterfly mating, new coupons and physical fit remain unverified.
  The local 2.4 mm web is nominal; remaining material after blending has not been measured.
- End foundation radius and shoulder have separate configuration inputs, but the current
  revolved corner requires them to equal the side foundation values. The column builder
  explicitly rejects mismatches rather than creating a discontinuity. A variable-profile
  corner transition is needed for unequal settings.
- Future divider end elevations at Y=56.4375, 111.125 and 165.8125 are Z=40.1729,
  27.5 and 40.1729 mm. Current divider ends are Z=46 and protrude above the new receivers;
  no divider was modified or rebuilt in Stage 2.
- Dishes are enabled by `END_DISH_ENABLED` and limited to 0.6 mm depth with a 2.4 mm
  nominal wall minimum; a Fusion cutter-bound guard rejects over-depth lofts. Receiver
  backs remain outside the cutter footprints. Section measurements and manufacturing
  validation remain outstanding. With the dished face on the bed, recess ceilings are
  initially unsupported; the reverse face has projecting receiver strips. Vertical
  printing has a narrow, interrupted footprint. None is verified support-free; supports
  are not assumed acceptable. Disabling dishes restores the nominal flat exterior face.
- The V15 Fusion log shows the corrected hardware run reached the last coupon and ended
  without a logged exception. This does not validate its fit, export or physical printing.
- Static assumptions give a 0.894 mm plan overlap between a centered 41.275 mm square
  bottle and each adjacent divider foundation, and an 8.35 mm total width excess against
  the assumed 215.9 mm tote with side pads (6.35 mm without). Actual dimensions are
  unmeasured; these are not 3D collision results.
- The 170.325 x 222.25 mm base half exceeds the assumed 220 mm bed along one axis; brim
  and non-axis-aligned placement are not evaluated.
- Remaining checks include finger seating and underside flushness, floor-key symmetry and
  web, divider pad/bottle clearance, end receiver interference, insertion sequence, strap
  loading and stacking. Functional Fusion assembly joints and stacking supports are not
  implemented. Interface validation is still unimplemented.
- Replacement is not transactional: a failed selected build can remove the prior group.
  Use a disposable design, not one with valuable external references.

## Manual review sequence

In Fusion, inspect the endwall exterior, evaluate the visible dish boundaries and decide
whether further Stage 2 refinement is needed before proceeding.
Selectively rebuild only `Joining Hardware` when requested to test the coupon visibility change.
Check section views and collisions at the coves and joints. Turn on the hidden `Joint Fit Coupons` subgroup and export the
individual pieces. Print representative coupons and verify clearance before full parts.
Keep `logs/SpiceTray.log` if a build fails. See the current Stage 6 section above for the
Voronoi candidate and diamond fallback.
