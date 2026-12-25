# SpiceTray V15.1 handoff

## Status

V15 is preserved in Git at `d9d366a`; V15.1 is an uncommitted review candidate.
`docs/DESIGN_STATE.md` is the current authoritative specification. The V15 state is
archived in `docs/versions/V15-design-state.md`. Do not print full-size parts yet.

V15.1 adds six individually selectable divider butterfly keys and matching mortises,
reduces side reinforcement to 4 mm total, adds symmetric 3.5 mm divider reinforcement,
and creates wall-joint coupons using the same joint generator. Four floor and four side
keys remain. A revolved R5 corner cove is joined to each column, with floor foundations
ending at the column boundaries. Existing selective rebuilds, appearances and defaults
remain in place.

## Limitations and evidence

- 28 focused Python/mocked tests pass; compilation and Pylance syntax checks pass.
  The earlier V15 full suite had two pre-existing legacy wall-pattern errors; the
  full suite was not rerun for V15.1.
- A V15.1 all-groups Fusion run logged completion of the floor, columns, sidewalls,
  end walls, divider sections, bridges, bottles and tote. Joining Hardware failed while
  constructing a sidewall coupon: no pad blend edges were found. The coupon subgroup was
  hidden during construction, a possible cause. It is now hidden only after construction;
  this change requires a Fusion retry.
- The user reports most of the model is not visible after the all-groups run. Those
  groups exist according to the dialog and their builders completed according to the log.
  Their effective visibility and Fusion's active component have not been verified.
- Cove continuity, groove trimming, butterfly mating, new coupons and visual/physical fit
  remain unverified. The local 2.4 mm web is nominal; remaining material after blending
  has not been measured in CAD.
- End foundation radius and shoulder have separate configuration inputs, but the current
  revolved corner requires them to equal the side foundation values. The column builder
  explicitly rejects mismatches rather than creating a discontinuity. A variable-profile
  corner transition is needed for unequal settings.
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

In Fusion, activate the top-level design and inspect browser light bulbs for the floor and
other missing groups; the run log shows their builders completed. Selectively rebuild only
`Joining Hardware` to test the coupon visibility change. Check errors, section views and collisions at
the coves and joints. Turn on the hidden `Joint Fit Coupons` subgroup and export the
individual pieces. Print representative coupons and verify clearance before full parts.
Keep `logs/SpiceTray.log` if a build fails. The future Voronoi floor is documented only;
the existing diamond lattice remains active.
