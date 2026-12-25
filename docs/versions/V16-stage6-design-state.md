# SpiceTray — Canonical mechanical design specification

**Design baseline:** V16 Stage 6 Voronoi floor candidate | **Status:** Stage 5.1
user reported faster rebuilding; Stage 6 requires a Floor-only Fusion rebuild and
interface checks. Do not print full-size parts or use valuable external references yet.

## 1. Authority and status

This is the cumulative authority for current mechanical intent, dimensions and reproducible
geometry rules. `src/config.py` is the implementation parameter source; derived values must
be calculated from its inputs. `AGENTS.md` governs code architecture and validation.
`docs/HANDOFF.md` records implementation state, deviations and evidence. Historical designs
are archived under `docs/versions/`; V13.6 is preserved in Git as commit `4097024`.

V16 Stage 1 corrected the corner sweep; Stage 2 changed endwall profiles and receivers.
Stage 3 introduced the low-center divider crest; Stage 4 added flowing reinforcement
pads, strap lofts and top rounds; Stage 5 added perimeter seam/key reveals.
Stage 5.1 preserves the geometric parameter register and makes handed parts true
reflections of a master. Stage 6 selects the optional Voronoi floor as the default candidate;
the diamond alternative remains available. Wall lightening and endwall dishing remain
disabled. Mating, structural performance and print validation remain open.

### Selective rebuild hierarchy

The fixed top-level names are `Floor`, `Corner Columns`, `Sidewalls`, `End Walls`,
`Swim Lane Walls`, `Center Bridging Panels`, `Joining Hardware`, `Bottles`, and `Tote`.
Floor, column, sidewall, endwall and divider groups contain `Primary` and `Mirrored`
subgroups. The bridge group contains the central sidewall and divider sections. Bottles
and tote reside only under their respective top-level groups. Names and ownership attributes
are centralized in `src/assembly/names.py`; builders use shared `src/config.py` inputs.
Reusable definitions are owned by their top-level rebuild group only. Repeated
identical shapes are component occurrences; a reflected handed shape is a distinct
printable component derived from the master solid by a Fusion mirror feature.
The reflected component has one final body, with the temporary seed removed.
Reflections are regenerated when the group is rebuilt, not live-linked to manual
master edits. Use proper rotations and translations for occurrences; never represent
a physical reflection as a negative-scale occurrence.

| Printable component family | Unique definitions | Quantity per layer |
|---|---:|---:|
| Floor half | 1 | 2 |
| Corner, hands A/B | 2 | 2 + 2 |
| Outer sidewall, hands A/B | 2 | 2 + 2 |
| Endwall | 1 | 2 |
| Outer-lane divider end, hands A/B | 2 | 2 + 2 |
| Center-lane divider end, hands A/B | 2 | 1 + 1 |
| Side bridge | 1 | 2 |
| Divider bridge | 1 | 3 |
| Floor, sidewall, divider butterfly keys | 3 | 4 + 4 + 6 |
| **Total, excluding coupons** | **15** | **37** |

Quantities refer to one layer, not one uniquely printable mesh per occurrence.
Divider families are grouped by their actual clipped profiles; outer lanes share the
higher crest and the center lane retains its lower crest. The flat center bridges
are shared across all three lanes. Identical endwalls use rotated occurrences.
Sidewall rounding follows the master on the opposite side; this corrects the old
far-side top-edge rounding asymmetry while preserving the nominal envelope and joints.
Symmetric longitudinal segmentation is required for this reuse strategy.
Joining Hardware retains its three butterfly-key subgroups and initially hidden
Joint Fit Coupons. Mock bottles reuse definitions by length.

The Fusion command uses the active design, shows existing groups and accepts any selection.
Default behavior replaces selected owned groups only. Optional direct affected dependencies
are added only if requested. An unowned same-name group, duplicate top-level name, or extra
occurrence of a group prevents replacement of that group. Selected root-level regular and
as-built joints are deleted and reported as unresolved; they are not recreated. Nested
joints, rigid groups, external references, and timeline-dependent features are not yet
handled safely or verified. Do not use the script in a design containing such references.
Failed replacements can leave the old group absent; the implementation is not transactional.
Mating-interface validation is not implemented and is reported as such.
Restart the script manually to open the selection dialog for each rebuild.
After selected rebuilds, the script requests activation of the root component to avoid
ghosting caused by a nested active component; failure is reported. The user confirmed
root activation during the Stage 2 Fusion rebuild.

Top-level browser visibility controls cover each type, bottles, tote and all bridging panels.
The user manages visibility manually in Fusion; primary/mirrored halves are organized beneath
each relevant type rather than having a single global half toggle. The native opaque progress
dialog was observed during the first Fusion build. The script does not create/close documents.

Status: **R** requested, **P** provisional input, **D** derived, **A** assumption and
**U** unresolved. A calculated or statically checked value is not proof of Fusion geometry,
fit, printability or physical performance.

## 2. Design objective and assembly

Replace the integrated V13.6 tray with a cabinet-like assembly of two identical lattice base
halves, separate sidewall panels, endwall panels and three internal swim-lane divider walls.
Keep four continuous longitudinal lanes and no transverse bottle compartments. Improve
vertical bottle clearance and outside-lane access without increasing the 222.25 mm width
before the tote is measured.

The base-half coordinate system remains X=0..170.325, Y=0..222.25, Z=0..46 mm. The second
half is the first rotated 180 degrees about Z and translated by `(340.65, 222.25, 0)`.
Panels are modeled flat in their own component-local XY plane and transformed upright in
the assembly; each manufacturing variant remains separately selectable/exportable.

Proposed assembly order: join the base halves and separately printed corner columns; slide
the two end panels and side panels down
into their separate corner-column grooves and bottom slots; slide the three divider panels
per lane down into their foundation slots and endwall grooves; apply adhesive after dry-fit.
The order is a design rule, not a validated insertion simulation. No corner dovetails are
used. Floor, sidewall and divider butterfly keys are generated separately for adhesive retention.
This sequence has not been simulated or physically checked.

## 3. Quantitative parameter register

All dimensions are millimeters.

| Parameter | Value / rule | Status |
|---|---:|---|
| Assembled length / width | 340.65 / 222.25 | R, unchanged |
| Base half length / width | 170.325 / 222.25 | D |
| Base halves per layer | 2, identical; second rotated 180 degrees | R |
| Layers shown | 1 by default; 3 in `PART='stacked'` | P |
| Overall assembled height | 46.0 | R |
| Floor lattice thickness | 4.0 | R |
| Usable panel height above floor | 42.0 | D |
| Nominal exterior side/end panel thickness | 3.0 / 3.0 | P |
| Swim divider panel thickness | 2.5 | R, initial |
| Maximum ghost bottle cross-section | 41.275 | A |
| Nominal vertical bottle clearance at full-height wall | 0.725 | D |
| Tote internal length / width / height | 349.25 / 215.9 / 155.0 | A, unmeasured |
| Tray-to-tote width excess | 6.35 total | D, interference risk |
| Layer pitch | 51.0417 | P, retained |
| Three-layer top Z | 148.0834 | D |
| Three-layer clearance to 155 mm tote interior | 6.9166 | D |
| Reserved lid clearance | 6.0 | R, statically met by 0.9166 |
| Nominal printer bed | 220 x 220 | A, Ender 3 V2 Neo |
| Exterior plan corner radius | R10 | P, retained |
| Inner corner radius below / at old rail | R7 / R6 | D from V13.6; panel equivalent pending |
| Corner column envelope / height | 14 x 14 / 42 above floor | P, interior cut back |
| Corner inner arc radius / receiver web | R8.6 / 2.0 minimum | P |
| Corner locating key / engagement | 2.5 square / 2.0 deep | P |
| Corner key clearance | 0.15 per side and at bottom | P |
| Base perimeter inward extension | 5.05 | P, includes 0.05 CAD overlap |
| Perimeter and divider foundation fillets | R5 | R, retained |
| End foundation shoulder / radius | 1.2 / R5 | P, separately configured; see corner constraint |
| Divider foundation receiver / shoulder / full width | 2.8 / 1.2 each side / 15.2 | D |
| Floor lattice minimum rib / diamond perpendicular opening | 3.0 / 16.5 | R, retained |
| Floor pattern | Voronoi by default; diamond retained | P |
| Voronoi site pitch / jitter / seed | 19.5 / 0.19 / 1606 | P |
| Voronoi centroid inset ratio / max opening span | 0.995 / 30.0 | P |
| Floor opening internal corner radius | R1 | R, retained |
| Diamond rib directions / perpendicular pitch | +45/-45 degrees / 19.5 | R / D |
| Axis-coordinate lattice pitch | `19.5*sqrt(2)` = 27.5772 | D |
| Base seam beam per half | 6 x 222.25 x 4 | P, retained |
| Assembled seam band | 12 wide | D |
| Finger tenon width / pitch / vertical depth | 8 / 22 / 4 | P |
| Finger-slot clearance / tip chamfer | 0.15 per side / 0.5 | P |
| Side/end corner groove clearance | 0.20 per side, 0.40 total | P |
| Endwall divider groove width | 2.9 = 2.5 + 2*0.20 | P |
| Endwall local receiver thickness | 5.0 | R, initial |
| Endwall receiver transition / exposed corner blends | R2.0 / R0.5 | P, Fusion-built |
| Endwall top Z / horizontal end flat | 46 at ends, 27.5 at center / 6 | P |
| Endwall selected interior upper-edge fillet | R0.8 | P, Fusion-built; see edge exceptions |
| Endwall dish maximum depth / minimum nominal face thickness | 0.6 / 2.4 | P, bounded cutter |
| Endwall dish receiver-side / bottom / top protected margins | 4 / 8 / 4 | P, local panel coordinates |
| Butterfly length / end width / waist | 16 / 8 / 4 | P |
| Butterfly corner radius / clearance per side | 0.6 / 0.15 | P |
| Butterfly minimum nominal surrounding web | 2.4 | P, unverified after blends |
| Side butterfly total thickness / exterior addition / root blend | 4 / 1 / R0.5 | P |
| Divider butterfly total thickness / additions each side / root blend | 3.5 / 0.5 / R0.35 | P |
| Butterfly pad end corner / center height above floor | R3 / 12 | P |
| Floor / side / divider key count | 4 / 4 / 6 | D |
| Panel sections per longitudinal wall | 3 | R, first iteration |
| Side panel joint break fractions | 0.3133 / 0.6867 of clear run | P |
| Divider panel joint break fractions | 0.3695 / 0.6305 of clear run | P |
| Common longitudinal swoop high / low Z | 46.0 / 27.5 | P |
| Side swoop start / span from each end | 42.0 / 42.0 | P |
| Divider crest rise / crest distance / descent length | 5.5 / 32 / 42 | P |
| Side / divider top rounds | R0.8 / R0.8 | P |
| Wall butt-seam edge reveal / wall butterfly bevel | 0.25 / 0.35 | P |
| Panel bottom rail height | 8.0 | P |
| Side/end upper rail heights | 4.0 / 8.0 | P |
| Side Voronoi sites / rows | 5 / 3 | P |
| End Voronoi sites per lane / rows | 2 / 2 | P |
| Voronoi jitter / centroid inset ratio | 0.2 / 0.95 | P |
| Voronoi minimum ligament | 4.0 | P |
| Voronoi deterministic seed | 140 | P |
| Strap slot per outer section / side | 24 x 6, R2.5 | P, retained function |
| Strap slot global Z | 35..41 | P |
| Strap reinforcement width / bottom Z | 34 / 30; top follows wall profile | P |
| Reinforced panel thickness at strap | 4.0 | P |
| Main divider upper Z / raised end Z | 27.5 / 46.0 | P, retained absolute profile |

`src/config.py` keeps floor, panel, finger, receiver, column, fillet, sweep, Voronoi,
structural support, segmentation, overall size and visualization inputs independently
configurable. Derived groove width is not an independent tolerance: it is divider thickness
plus the configured receiver clearance.

## 4. Base and lattice

The 4 mm floor is through-open, with no continuous skin. The pattern is selected by
FLOOR_PATTERN in src/config.py. Stage 6 defaults to "voronoi"; choose "diamond"
to regenerate the prior rounded diamond floor without changing the assembly.
Both use one deferred-compute opening sketch, cut only a separate floor slab,
then join that slab to the unchanged perimeter, divider foundations and seam structure.
The existing finger and butterfly sockets are cut after the join. The base is one
solid and the second half is still an identical rotated component occurrence.

The diamond option retains the V13.6 centered 3 mm ribs, 16.5 mm perpendicular
opening and R1 fillets, including partial boundary cells. The Voronoi alternative
reserves four rectangular swim-lane fields, with full solid bands over foundations,
corner columns and butterfly receivers. Create complete inset convex cells within
each lane only, never partial holes intersecting protected material.
Generate staggered odd/even rows of sites with moderate deterministic jitter.
Reflect sites across the longitudinal centerline of the half; generate two near
lanes and reflect the complete cells to the far lanes. Inset all cell bisectors
by half the 3 mm rib width on either side; contract each cell about its centroid
by 0.995. Fillet each convex corner with a true tangent R1 arc.
A degenerate cell, inadequate arc clearance, narrower-than-3 mm rib or span over
30 mm is rejected before slab creation rather than silently drawing a bad hole.
See section 11 for the current field dimensions and validation.

Retain the legacy R5 perimeter and add straight single-sided R5 foundations beside side and
end panels. The divider foundation has a 2.8 mm slot region, 1.2 mm horizontal shoulders,
and R5 concave sections on both sides: total width 15.2 mm. Shoulder tops are Z=9; the
bottle resting plane remains Z=4. The shoulder/arc junction is intentionally sharp, as
approved by the user to preserve R5 and the 15.2 mm width; it is not tangent.
The corner cove is joined to each column, not duplicated in the floor. At the near end
its revolved cross-section lies in the column's X,Y=0..14 quadrant and above Z=4. Its
X/Z profile matches the end foundation (inner X=3.15, shoulder end X=4.35, outer X=9.35)
and revolves about the vertical axis at (14,14): Fusion extent -90 degrees for the
Y=0 master column. The opposite primary corner is its physical reflection; rotating each
hand 180 degrees gives the opposite-end corners. Cut the panel grooves after joining the cove. Floor foundations stop at the
column boundary; the column cove meets them there without intentionally overlapping their
volumes. The user-reviewed rebuilt corner looks substantially better, but further design
refinement is deferred. Column/cove and floor/cove contact, groove cuts and surface
continuity still require Fusion section and interference checks.

End foundation radius and shoulder have separate inputs. **Current limitation:** the
revolved corner requires the side and end profiles to match and rejects unequal settings;
a variable-profile transition is needed before they can differ in an assembled build.
Bottom finger receivers are cut through the 4 mm floor. Side and end slots are 3.3 mm wide
and extend 0.15 mm beyond the exterior base face, so they are edge-open rather than enclosed.
At the exterior corner
columns, side and end channels occupy distinct, perpendicular regions. The unnecessary
center seam posts have been removed; the center bridge panels cross the seam and use floor
finger slots.

Separate corner columns start at Z=4 and extend to Z=46. Each has a 2.5 mm square key extending
2 mm below its base, centered 6 mm from each adjacent exterior edge. A 2.8 mm square blind
floor socket is cut from Z=4 to Z=1.85, leaving 1.85 mm of nominal floor underneath. The
0.15 mm key clearance applies on each side and at the bottom. Rebuild both floor and columns
when these dimensions change. The R10 exterior corner remains unchanged. Verify the keyed
connection, R5 foundation interference and fit in Fusion; the new geometry is not yet validated.

## 5. Lanes and bottle envelope

Four lanes use the existing 222.25 mm width allocation:

`clear lane width = (222.25 - 2*3 - 3*2.5)/4 = 52.1875`.

The nominal lane centerlines remain Y=29.09375, 83.78125, 138.46875 and 193.15625; divider
centerlines remain Y=56.4375, 111.125 and 165.8125. Keep the existing rounded interior
corners. A centered 41.275 mm round bottle has a nominal 0.725 mm vertical margin under a
full-height Z=46 panel. The square/round/octagonal bottle orientations and actual insertion
path remain unverified; do not require a fixed bottle orientation.

The mock tote width is 215.9 mm, versus the 222.25 mm tray width. The 6.35 mm total
interference is intentionally shown by the ghost tote and is not solved by increasing tote
or tray width. Including opposing 1 mm butterfly pads increases the assumed total excess to
8.35 mm. The 15.2 mm divider foundation overlaps a centered 41.275 mm square bottle's
plan footprint by approximately 0.894 mm per adjacent divider; this is a plan calculation,
not a 3D collision test. Measure the actual tote's usable width, taper and length before changing the
tray envelope or claiming fit.

## 6. Corner columns and sidewall panels

Each corner column retains its 14 x 14 mm panel-interface envelope, but removes material
from the interior with a concave R8.6 arc centered 14 mm from the two exterior edges.
The R10 outside arc is unchanged. The curved interior leaves a nominal 2 mm web behind each
3.4 mm-wide side/end receiver. The web and resulting arc radius are configurable. Each
column has perpendicular vertical rectangular grooves for the side and end panels; groove
width is the corresponding panel thickness plus 0.40 mm total clearance. Panels descend
along Z; channels are not dovetails. Permanent retention is adhesive after dry assembly.

Sidewall panels are separate, printable components, with bottom 8 mm finger tenons on a
22 mm pitch, 4 mm vertical engagement, and configurable 0.15 mm clearance per side. Their
upper edge uses the common longitudinal profile described in section 7. Full-height ends,
corner tongues and local strap regions are retained. The upper profile does not raise
the base or reduce the nominal 42 mm full-height clearance at the raised ends.

Each side's 24 x 6 mm R2.5 strap slot is positioned at global X=30 on the first half and at
its 180-degree counterpart on the other half, Z=35..41. The panel has a rounded 34 x 16 mm
local patch starting at global Z=30 and following the swoop at its upper edge, thickened
locally from 3 to 4 mm. Decorative wall openings are disabled; the functional strap slot remains. Webbing path,
stress and clearance still require physical review.

For a future optional organic pattern, create 5 x 3 sites in local panel field
`X=12..(panel length-12), Y=8..21.5` at current settings. The vertical field bounds derive
from the configurable bottom and upper rail heights, low wall height and ligament margin.
Apply deterministic bounded jitter (0.2 cell size,
seed 140), form nearest-site Voronoi cells by half-plane clipping, inset each shared
bisector by 2 mm on both adjacent cells, and contract remaining vertices by 0.95 about the
cell centroid. This establishes at least 4 mm between neighboring openings before further
contraction. Check opening closure, rails, strap patch margins and minimum ligaments in
Fusion; the polygon pattern is a first visual pass, not an optimized stress lattice.

## 7. Endwall panels and dividers

End panels span between the corner columns, with bottom fingers matching base slots. Each
panel is modeled locally from X=0 to 194.25, with Y=0 at the Z=4 floor plane and local
thickness Z=0..3. Full-height corner tongues remain. The top has 6 mm flats at the
ends and four tangent circular arcs generated with `longitudinal_profile`, using local
high 42, low 23.5 and transition span `194.25/2 - 6 = 91.125` mm. The assembled
center elevation is Z=27.5; the high end is Z=46. `END_PANEL_TOP_FLAT` and
`END_PANEL_CENTER_TOP_Z` control the transition.

The three divider receivers are centered at tray Y=56.4375, 111.125 and 165.8125 mm
and are 2.9 mm wide. Each 5 mm wide local thickening increases wall thickness from
3 to 5 mm; its sides are blended R2 into the wall and exposed corners rounded R0.5.
Grooves cut only the 2 mm thickened portion, leaving 3 mm backing behind the groove,
and extend to the bottom. The panel and receivers are trimmed together to the swoop.
Their nominal future divider termination elevations are Z=40.1729, 27.5 and 40.1729 mm,
respectively, from the exact profile at each centerline. Existing dividers remain at
Z=46 at their ends and temporarily protrude 5.8271, 18.5 and 5.8271 mm above those
intersections. Do not treat this transitional assembly as the final joint design.

Exposed interior top-edge segments outside protected receiver zones receive R0.8 fillets.
The exterior bed-facing top edge, corner tongues and receiver-adjacent edges remain sharp
to protect the backing and interfaces; the requested R0.4 exterior treatment is deferred.
The top rounds and joints require section checks. Thickness is measured through the wall
away from intentional exposed edge rounds.

With `END_DISH_ENABLED=True`, four separate shallow exterior recesses are lofted, one in
each receiver-separated region. Bounds use 4 mm horizontal clearance beyond the panel ends
or 5 mm receiver strips, at least 8 mm above the panel bottom, and at least 4 mm below the
lowest swoop point over each region. Three concentric ellipse profiles at depth fractions
0, 0.25 and 0.70 use scales 1, 0.75 and 0.45; a tangent point ends the loft at depth
0.6 mm. Each cutter must be one solid and its Fusion bounding box is checked against its
footprint, 0.6 mm depth and 2.4 mm minimum wall before cutting. Receiver backs are protected
from dishing; disable `END_DISH_ENABLED` for a flat exterior. The Fusion images show visible
oval outlines and surface seam lines; gradual boundary tangency and visual acceptability
are not established. These are exploratory lofts, not optimized surfaces.

When wall lightening is eventually enabled, endwall Voronoi
sites are generated independently inside
each lane, with the same deterministic jitter, 4 mm ligament and 0.95 cell contraction;
the 5 mm receiver strips and 4 mm surrounding margin stay solid.

Sidewalls use a symmetric longitudinal profile: top Z=46 through X=42, then two
tangent arcs descend over 42 mm to Z=27.5. The 42 mm shoulder is the 30 mm strap
center plus half the 24 mm opening. Side straps and joint pads use lofted transitions.
The divider profiles instead begin at the endwall height at their lane center and
rise to a small crest, then fall to Z=27.5. The crest is the lesser of Z=46 or the
terminal height plus 5.5 mm; rise distance 32 mm and descent span 42 mm. The center
lane starts at Z=27.5 and crests at Z=33, while the two outer lanes match their
higher endwall receivers. Clip the same assembled profile at each segment boundary.
Current center bridges are flat at Z=27.5. Preserve the top rounds, 0.25 mm free
vertical seam chamfers and 0.35 mm wall-key bevels. Floor keys are unchanged.
Separate full-height stacking supports are not implemented or validated.

Divider bottoms use rectangular 8 x 4 mm tenons on the common 22 mm pitch, seated in the
radiused foundation slots. Divider tongues extend 5 mm from the panel end toward the outer
wall, engaging the 2 mm deep groove behind its 3 mm backing. The matching groove width is
2.9 mm (2.5 mm nominal panel plus 0.4 mm total clearance). Circular divider openings are disabled pending structural review; their stored
V13.6 absolute X/Z coordinates and mirror rule are retained for later evaluation.

## 8. Staggered panel joints and assembly

The sidewall clear run is X=14..326.65. Breakpoints are calculated by fractions
`(0.3133, 0.6867)`, giving X=111.9532 and 228.6968 for the current footprint. The center
section crosses the base seam at X=170.325.

Divider panels span X=8..332.65 to enter the endwall grooves. Break fractions
`(0.3695, 0.6305)` give X=127.9582 and 212.6918. Their joints are about 16 mm offset from
the sidewall joints, and the central divider segment also crosses the base seam. These
break fractions scale with the configured tray length. Four sidewall butterfly mortises
cross the two joints on each side at Z=16; keys are 4 mm thick, with 1 mm reinforcement
outward and the interior face flush. Six divider keys cross the two joints in each of the
three divider walls at Z=16; thickness is 3.5 mm, with 0.5 mm added to each face.
The pad's panel-local outline extends 13.55 mm from the joint, from local height 5.45
to 18.55 mm, with R3 corners at the remote end. Root blends are R0.5 for sidewalls
and R0.35 for dividers. These dimensions derive from half key length/width, configured
clearance, the 2.4 mm nominal web and R3 end corners. Side, divider and floor key outlines,
clearances and nominal web inputs are separately configurable. Four floor mortises cross the base seam, one per lane,
through the 4 mm floor. Half mortises and their support pads are mirrored with the identical
base halves. All keys use the same six-corner rounded outline, offset normally by 0.15 mm
for the mortise. The seam beam is locally widened to cover the nominal outline plus 2.4 mm
web. Fillet topology, minimum material, clearance and flushness require Fusion inspection.

Finger patterns use `xi = xc + (i-(N-1)/2)*22`, retaining 10 mm end margins and choosing
the largest count whose clearance-expanded intervals avoid the base seam. The floor and
panel builders use the same rule, and slots expand by 0.15 mm on each side. Slot and
tenon alignment, remaining material, chamfers, and assembly insertion remain unverified.
The pattern algorithm does not dynamically test every butterfly, lattice edge or receiver
for sufficient remaining material; those exclusions still require design validation.

## 9. Static validation and visualization

Pure-Python calculations cover section boundaries, center-seam bridging, joint dimensions,
Voronoi bounds, nominal bottle vertical clearance, tote-width excess, three-layer vertical
clearance and rectangular bed fit. Static results for the current parameters:

- Base half plan size is 170.325 x 222.25 mm. On a nominal 220 x 220 mm bed it exceeds one
  axis by 2.25 mm, before brim; printer-bed fit therefore fails this static check.
- Side sections, divider sections and end panels fit within 220 x 220 mm by their rectangular
  envelopes, before brim and local tongue additions.
- Three-layer top is Z=148.0834 against the assumed 155 mm tote interior (6.9166 mm).
- The reserved 6 mm lid clearance is met statically by 0.9166 mm; there are no stacking
  supports or actual loaded-stack measurements in this iteration.
- Tote interior width is 6.35 mm smaller than the tray, or 8.35 mm with side pads.
- Divider foundation overlaps the assumed centered square bottle footprint by 0.894 mm.

The selection dialog builds the chosen groups in the current design. The previous
`PART='stacked'` path is not available in the V14.2 entry point.
`SHOW_EXPLODED=True` offsets panel components for an exploded view. Separate
Fusion components can be selected and exported individually; a scripted export workflow is
not implemented. View fitting and progress reporting remain enabled.

No material volume or opening percentage is calculated. Static tests do not establish
Fusion kernel success, component interference, bridge quality, printer fit, strength or
physical performance.

### Outstanding geometry corrections

The user reported the earlier longitudinal wall profiles looked good. V15.1 component
builders ran in Fusion, except that hardware failed during coupon construction. A V16
corner-only rebuild completed, and one supplied corner close-up was visually reviewed;
the user considers the immediate defect fixed. The Stage 2 endwall-only rebuild also
completed, and supplied images show the swoop, receiver tops and obvious oval dish
boundaries. Other corners, reinforced wall joints and revised coupons need further inspection.
Still required: check R5 foundation interference, receiver and bottle clearances,
panel seating and flush undersides; verify strap reinforcement and add necessary stacking supports.
Keep wall lightening off until the structural geometry is reviewed and approved.
Maintain the 46 mm overall height, 4 mm lattice, 42 mm
nominal clearance, R5 foundations and unchanged width while correcting geometry.

## 10. Manufacturing and open review gates

Target FDM with panel components printed flat in their local XY orientation. No production
slicer settings are approved. Inspect wall count, bridges, bed/brim fit, finger clearances,
receiver cuts, adhesive fit, base rigidity, strap loading, bottle removal and tote clearance.
The panel-local exterior is the previously flat bed-facing surface. With dishes enabled,
that orientation leaves the recess ceilings unsupported initially; bridging or temporary
support may be needed, neither is assumed acceptable for production. Turning the dished face
up puts the 2 mm raised receiver strips against the bed and leaves intervening areas
unsupported. Vertical printing would leave a narrow, interrupted contact area and needs
stability evaluation. No support-free orientation has been demonstrated. Compare slicer
previews and small physical samples, including the flat-face option, before choosing a
manufacturing strategy.
Four representative finger, sliding, corner and butterfly coupon pairs are generated under
the initially hidden hardware subgroup outside the tray for independent export. Their
receivers are 24 x 20 x 4 mm; the corner socket is 2.15 mm deep, while the other sockets
are through-cut. Rectangular inserts measure 8 x 3 x 4, 12 x 2.5 x 4 and 2.5 x 2.5 x 2 mm
respectively, with their corresponding joint clearances, each on a 2 mm handling plate.
The floor butterfly coupon uses the 4 mm floor key and mortise. Additional sidewall and
divider butterfly coupons each use two 20 x 23.5 mm panel halves built with the same pad,
blend and half-mortise generator as the actual wall, plus the corresponding separate
4 mm or 3.5 mm key. The closed-hole sliding coupon does not reproduce the full sliding
channel, and rectangular coupons omit finger-tip chamfers. Print and test coupons before
full parts.
The clearances are provisional, not calibrated for the Ender 3 V2 Neo's 0.4 mm nozzle.

Do not print full-size parts until the 2.25 mm bed overrun and tote-width conflict
are resolved by measurement or a user-approved design change.

The user reports that V13.6 printed successfully and appears reasonably strong; destructive
strength testing was not performed. V15's corrected hardware build reached the final
butterfly coupon in Fusion without a logged exception. In a V15.1 all-groups Fusion run,
hardware failed while constructing a wall coupon; other group builders completed.
An active nested component was a suspected cause of ghosting; the user confirmed automatic
root activation after the Stage 2 Fusion rebuild.
Component alignment, insertion order, bottle/tote interference and physical behavior remain
unverified.
V13.6 geometry is archived in `docs/versions/V13.6.md` and preserved at Git commit
`4097024`.

## 11. Voronoi floor candidate configuration and review

- Four protected opening fields per half. At current settings their X bounds are
  14..156.325 mm and Y bounds are 9.35..48.8375, 64.0375..103.525,
  118.725..158.2125, and 173.4125..212.9 mm. These derive from the side/end
  foundation profiles, divider foundation width, corner envelope, seam beam and
  butterfly-pad extent. The 14 mm symmetric exclusion is intentionally conservative;
  the existing 6 mm seam beams are unchanged but the adjacent slab stays solid.
- Current pattern generates 15 full cells per lane (60 per half, 120 per layer),
  with exact R1 circular tangent corners, moderate variation, and three-site interior
  junctions. The shortest actual straight sketch segment exceeds 4 mm. The opening
  polygons are approximately 21–29 mm across their longest diagonal before filleting.
- All clear openings are inset at least half a rib from the field boundary and
  paired interior bisectors. Verify physical bottle support, structural loading and
  printability; static geometry does not prove stiffness, long-term strength,
  print duration or material savings.
- Both options use the same protected-body and receiver construction. Rebuild only
  Floor to compare Voronoi against diamond; no other component must be regenerated
  for a pattern switch. Use the same filament and print settings for comparison.
- Source-level tests verify centering, full-radius tangency, disjoint cells, minimum
  ligament and protected bounds, three-way interior junctions, maximum span,
  unchanged diamond profiles, and mocked single-sketch cut/join.
