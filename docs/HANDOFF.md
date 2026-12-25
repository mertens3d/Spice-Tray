# SpiceTray V15 handoff

## Status

V15 is an uncommitted review candidate. V14.2 is recoverable at `b68a6ea`; its design
state is archived in `docs/versions/V14.2.md`. See `docs/DESIGN_STATE.md` for current
parameters and geometry rules. Do not treat this candidate as print-ready.

The independent selective-rebuild architecture remains in place. Builders now include
rounded floor and sidewall butterfly keys, centered finger patterns, foundation shoulders,
end-receiver corner rounding, strap/swoop changes, appearances and representative joint
coupons. `Joining Hardware` contains separate floor and side key groups and a hidden
`Joint Fit Coupons` subgroup. Each coupon piece is a separate component; these are
clearance samples, not exact reproductions, and omit finger-tip chamfers.

The approved 15.2 mm divider foundation retains R5 and a 1.2 mm horizontal shoulder;
its shoulder-to-radius junction is sharp rather than tangent. Exterior finger slots
are open at the exterior edge. Slot and pad topology must be inspected in Fusion.

## Evidence and risks

- 24 focused pure-Python and mocked geometry/rebuild tests passed; compilation and
  Pylance syntax checks passed for the principal changed geometry modules.
- Full discovery ran 36 tests with two pre-existing legacy wall-pattern errors caused by
  V14-era dimensions; 34 passed. Wall lightening is disabled in this candidate.
- A Joining Hardware-only Fusion rebuild generated the eight keys, then failed because the
  finger coupon insert contained two bodies. The group was not completed. The insert now
  uses a single blank with cuts instead of joining a peg to a plate; retry in Fusion.
  Coupon construction after this change, mating, opacity and physical fit remain unverified.
- Static assumptions indicate 0.894 mm plan overlap between a centered 41.275 mm square
  bottle and each adjacent divider foundation, and 10.35 mm total width excess against
  the assumed 215.9 mm tote with side pads (6.35 mm without pads). Actual tote and bottle
  measurements are needed. Neither result is a 3D collision simulation.
- The 170.325 x 222.25 mm base half exceeds the assumed 220 mm bed along one axis; brim
  and non-axis-aligned placement are not evaluated.
- Remaining checks include half symmetry, floor seam and wall key mortises, minimum
  surrounding web after fillets, finger/slot alignment and underside flushness, exterior
  edge-open slots, foundation transitions at corners, endwall/divider insertion and
  remaining material, bottle orientation, tote clearance, strap loading, and assembly
  order. Stacking interfaces remain outstanding.
- Root-level affected Fusion joints are removed and reported; joints are not generated.
  Interface validation is still unimplemented. Failed replacement is not transactional;
  use a disposable design, not one with valuable external references.

## Next manual review

Run Fusion in a disposable active design. Rebuild related groups together when inspecting
their mating interfaces: floor and joining hardware first, then sidewalls and bridges,
then columns, endwalls and divider panels. Check for failures in each component and inspect
sections for actual geometry. Turn on the hidden coupon group and export each coupon
component for calibration before any full-size print. Rebuild individual groups repeatedly
to verify unchanged groups remain unchanged. Preserve errors and `logs/SpiceTray.log`
for diagnosis.
