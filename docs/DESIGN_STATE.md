# SpiceTray V13.4 design state

## Status and evidence
V13.4 is a geometry-review candidate, not an approved print design. The user reports that
V13.3.1 executed in Fusion and generated geometry reasonably quickly; V13.4 has not been
executed in Fusion. V13.3.1 remains in Git (`V13.3.1` tag and progress-dialog follow-up
commit `c7c1cee`); archived reports are in `docs/versions/`.

## Design values
Dimensions are mm. Requested or provisional values: assembled length 340.65, width 222.25,
half length 170.325, corner radius 10, exterior wall 3, four lanes, divider thickness 2.5,
divider height 20 above lattice, divider base radius 5, floor rib width 3, rib depth 7.5,
perpendicular opening 16.5, seam beam 6 per half by 7.5 deep, raised end flat 5 and
transition 30. Three-layer pitch is 51.0417; available tote height 159.125 and reserved lid
clearance 6 are user-provided. Assumed maximum bottle diameter is 41.275.

The existing active model height is **46**, not the 48 previously reported:
`FLOOR=0`, `DEPTH=46`. This discrepancy is not resolved by changing geometry.
Vertical pitch-derived clearance above the lattice is 43.5417; it is not a verified
measurement of the actual Fusion model.

## Current geometry and calculated clearances
Three interior dividers bound four nominal 52.1875-wide continuous lanes. Their solid
12.5-wide bases and wall-side bases extend from z=0 to 7.5. Five-millimeter concave
transitions above them leave 42.1875 minimum width at the lattice surface; a centered
41.275-wide square envelope has only 0.45625 lateral clearance per side there.
These calculations do not establish physical bottle fit.

The unreinforced lane length is 334.65 between the nominal end-wall inner faces.
The 4-wide upper rail reduces straight-line length to 332.65 at its elevation. A centered
41.275-wide square envelope in an outer lane additionally meets the rounded upper-rail
corner, with calculated minimum x about 4.202 at each end, or 332.246 total. Round and
octagonal envelopes need Fusion interference checks.

The seam is a full-width 6-by-7.5 beam in each half, without dovetails or hardware.
When assembled, two intended flush faces make a 12-wide band. No stacking engagement is
designed. Structural joins and flushness have not been Fusion-verified.

## Lattice and perimeter
The centered floor pattern has two 45-degree rib families, 19.5 perpendicular pitch, and
16.5 nominal perpendicular openings. The pre-protection pattern is mirror-symmetric about
both half-footprint centerlines. Clipped partial ribs extend to the perimeter and seam;
each end is intended to overlap a protected structure. Floor opening estimate is 51.236%
of the exterior half footprint, using 0.25-mm sampling including solid beams and perimeter.

Wall diamonds are centered per wall, with a 23.3345 diagonal, 27.5772 longitudinal pitch,
and 14-mm protected end zones. Five openings per side and seven per end are calculated.
Top rail is z=34..46, 4 mm total thickness; lower perimeter is z=0..7.5, 3 mm nominal
wall plus local beams. Corner outer radius is 10, inner radius 7 below and 6 at the upper
rail. Strap slot remains 24 by 6 with 2.5 radius.

## Outstanding
Fusion must verify sketch profiles, actual connectivity/body count, boundary ribs, absence
of unwanted corner fragments, wall openings/strap, symmetric seam alignment, bottle
clearance and component volumes. User-reported tote width 215.9 in the old visualization
is smaller than the 222.25 tray width and is not confirmed as a physical measurement.
Replacement hardware and stacking engagement remain deferred. No slicing or printing
is authorized by this milestone.
