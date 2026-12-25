# SpiceTray V16 Stage 2 handoff

## Status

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
Keep `logs/SpiceTray.log` if a build fails. The future Voronoi floor is documented only;
the existing diamond lattice remains active.
