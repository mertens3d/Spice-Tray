# SpiceTray — Canonical mechanical design specification

**V16 Stage 7 candidate.** User approved the Stage 6 Voronoi floor and the
new swooping wall concept. Stage 7 is not yet validated in Fusion or physically.
The complete preceding specification is archived under
`docs/versions/V16-stage6-design-state.md`.

## 1. Authority, assembly and component reuse

`src/config.py` is the implementation parameter source. Use the active Stage 7
settings, not historical defaults. `docs/HANDOFF.md` records tests and open gates;
`docs/CODE_MAP.md` is the Python navigation guide. Keep one layer of four
longitudinal swim lanes and no transverse bottle partitions. All top-level
rebuild groups and occurrence reuse remain independent.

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
higher crest and the center lane retains its lower crest. The low-crested center bridges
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


## 2. Dimensions and stacking geometry

All dimensions are mm. P = provisional, D = derived, A = assumed, R = retained.

| Parameter | Nominal value | Status |
|---|---:|---|
| Assembled footprint | 340.65 × 222.25 | R |
| Identical base halves | 170.325 × 222.25; rotate second 180° | R |
| Floor thickness | 4.0 | R |
| Overall bearing height / layer pitch | 49.5 / 49.5 | P |
| Corner top / height above floor | 43.5 / 39.5 | P |
| Bottle height above resting plane | up to 41.275 assumed | A |
| Clear vertical margin at stack plane | 4.225 | D |
| Three-layer height / assumed lid clearance | 148.5 / 6.5 | D |
| Nominal side/end wall / divider thickness | 3 / 2.5 | R |
| Side/end seat maximum local thickness | 5 | P |
| Corner radius / column plan envelope | R10 / 14 × 14 | R |
| Divider foundation / perimeter coves | R5; 1.2 shoulder | R |
| Tote interior assumed | 349.25 × 215.9 × 155 | A |
| Printer bed assumed | 220 × 220 | A |

Long sidewall silhouette is mirrored about X=170.325. Corner top starts lower at
X=14, rises via tangent biarcs to a horizontal load crest at X=24..42, descends
over 42 mm to Z=27.5, stays low, then rises to a modest Z=31.5 middle crest.
Mirror the entire profile at the center. The end-wall local X coordinate starts
at tray Y=14. Each end has a lower corner, a flat Z=49.5 landing at local X=10..24,
a 50 mm transition to Z=27.5 and no middle crest. Endwall/sidewall corner
tongues meet the lower corner columns. Interior dividers follow end-wall heights,
rise toward a crest 32 mm inward and descend over 42 mm; their crest is capped at
Z=46.5 and their middle crest is Z=29.5. No divider or corner should take stacking load.

Eight perimeter lands (two per wall) bear on the solid underside perimeter bands
of a second identical tray. The side strap loft doubles as the widened crest;
end seats are separate one-sided tapered loft features merged into the panel.
Maximum thickness is 5 mm, widened toward the inside. All primary landing
surfaces remain at Z=49.5; avoid rounding or cutting through them. The plan
overlap is with solid floor perimeter material, not a Voronoi opening. This is
a vertical bearing concept; positive lateral stack registration and loaded
bearing strength are not established. The user may refine the seats after review.

## 3. Lane layout, finger joints and component seams

Four lanes have nominal clear width (222.25 − 2×3 − 3×2.5)/4 = 52.1875.
Lane centerlines Y=29.09375, 83.78125, 138.46875, 193.15625; divider centerlines
Y=56.4375, 111.125, 165.8125. No bottle height restrictions along a lane.
Mock bottles remain ghosted and separate from printable geometry.

Side run X=14..326.65, break fractions 0.3133/0.6867 ⇒ 111.953245 and
228.696755. Divider run X=3..337.65, break fractions 0.3695/0.6305 ⇒
126.653175 and 213.996825. Bridge segments stagger relative to the floor seam.
Finger width 8, pitch 22, depth 4, margin 10, fit allowance 0.15 per side,
tip chamfer 0.5. Identical section and centered finger formulas drive both
panel fingers and floor slots. Rebuild Floor whenever divider run changes.

Corner groove clearance 0.20 per side. Corner key 2.5 square, 2.0 engagement,
0.15 side/bottom clearance. Four floor, four side and six divider butterfly
keys: length 16, end 8, waist 4, R0.6 corners, receiver offset 0.15, nominal
surrounding web 2.4. Side total thickness 4 (1 inward); divider total 3.5
(1 on one face, not a symmetric projection). Both pads use a 3 mm gradual
transition. Wall key centers Z=16. Floor key remains 4 mm thick. No stops;
glued through keys. Key bevel 0.35. Side pad and strap thickening are on the
same inward face, so the exterior is the flat bed face. Divider has one flat
face. The corner/master component reuse and per-layer quantities are retained.

Common reveal: finish pads, mortises, holes and eligible top rounds first,
then chamfer the actual mating seam edges by 0.25 mm at equal distance.
Both sides use the same function and nominal dimensions, including pad
transitions and top edges; do not select only nominal flat-wall edges.
Exposed corner tongue and receiver edges use the same bevel; the corner
groove fit gap means the visible assembled corner reveal may be wider than
a tight butt seam. Verify with Fusion close-ups; the chamfer on curved
loft transitions is kernel-sensitive and not yet measured.

## 4. End wall joints and flat-print intent

Remove all projecting divider receiver columns and the old endwall dish
feature. The end wall is a flat 3 mm panel with six through-mortises.
Each divider end has two horizontal through-tenons, 2.5 mm thick × 5 mm
high, with local center heights 9 and 17 above floor (global Z=13 and 21).
The 2.9 mm wide × 5.4 mm high mortises give 0.20 mm clearance per side;
R0.30 male edges, R0.50 mortise corners. Tenon projection 2.90 mm leaves a
0.10 mm recessed end at the exterior face. Keep the lower radiused base cove
on the floor; the new divider ends span to the inner endwall plane.
Dry-fit upper frame and both end panels before lowering the finger-jointed
assembly into the floor. Sequence is a proposed assembly procedure, not a
validated motion simulation; do not glue until it is proven. No sliding
receiver or manual secondary machining is intended.

Side slot width 24, height 6, R2.5. Slot bottom at Z=37.5; thickened strap
land begins below it and follows the high bearing crest. Interior top edge
rounding R0.8 where eligible; preserve flat bed faces, tabs, and horizontal
stacking lands. Separate wall printing is intended to avoid vertical
overhangs, but actual slicer preview and coupons must confirm it.

## 5. Rounded Voronoi wall openings

Enable with `ENABLE_WALL_LIGHTENING`; turn off without changing other
geometry. Deterministic jittered sites, nominal pitch 15, minimum ligament 3,
R1 opening corners, minimum raw polygon area 35 mm². Clip to conservative
profile-height bounds (minimum 3.5 mm top rail) and solid protected zones;
retain at least 8 mm at the panel bottom, 4 mm nominal end margin plus
the half-rib inset. Trim convex cells away from keepouts; omit slivers that
cannot accept full-radius fillets. Never cut strap reinforcement, key pads,
corner tongues, stacking seat footprints or tenon centers. Endwall keeps
continuous solid vertical strips around all divider mortises. One deferred
sketch and through-cut per wall, with exact circular corner arcs.
This is a first-pass variable opening field for visual and structural review.
No numerical opening percentages or strength claims.


## 6. Base and lattice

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
See section 9 for the current field dimensions and validation.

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

Separate corner columns start at Z=4 and extend to Z=43.5. Each has a 2.5 mm square key extending
2 mm below its base, centered 6 mm from each adjacent exterior edge. A 2.8 mm square blind
floor socket is cut from Z=4 to Z=1.85, leaving 1.85 mm of nominal floor underneath. The
0.15 mm key clearance applies on each side and at the bottom. Rebuild both floor and columns
when these dimensions change. The R10 exterior corner remains unchanged. Verify the keyed
connection, R5 foundation interference and fit in Fusion; the new geometry is not yet validated.



## 7. Static validation and outstanding constraints

- 4.225 mm nominal bottle margin; 6.5 mm lid margin based on assumed dimensions.
- 222.25 mm tray width exceeds the unmeasured 215.9 mm ghost tote by 6.35 mm;
  no added outward side pads in Stage 7. The user observed spare physical width,
  but actual tote taper/width still needs measurement.
- Floor half exceeds the nominal 220 mm bed by 2.25 mm; no brim allowance.
  Panel envelope fits nominal bed, but slicing and clearance remain open.
- Retained base foundation has approximately 0.894 mm plan overlap with a
  centered 41.275 mm square bottle. This is not 3D interference evidence.
- Check mating slots/fingers, corner grooves, shelf contact, actual stack
  registration, glue insertion order, strap load, bottle access and Voronoi
  wall stiffness. Print coupons first. The 3 mm web is a candidate, not a
  proven long-term safety or strength threshold.
- Selective rebuild remains non-transactional and uses the active Fusion
  design. Use a disposable copy. All geometry groups must be rebuilt once
  for Stage 7 because corner heights, panel sections, fingers, hardware
  and placements are changed. Rebuild separately after that for iteration.
- Test results: 73/75 pass; two pre-existing inactive circular-perforation
  tests still fail. New Stage 7 geometry tests pass; Python compilation passes.
  Fusion kernel, printability, fit and load testing have not been run here.

## 8. Manufacturing and review gates

The base halves share one definition; genuine handed variants use reflected
BRep solids and proper rotations. Keep the existing fixed top-level groups,
ghost visibility and coloring. Orient each side/end panel with its exterior
flat face down; orient dividers with local Z=0 down. Export the separate
printable components. Keep joining coupons available under hidden Joining
Hardware subgroup. End tenon coupon is a nominal rectangular fit test;
print an actual rounded tenon/mortise section before final assembly.
Do not print the complete tray until the bed and tote assumptions and the
current interface geometry are reviewed. No stack load or safety claim.

## 9. Voronoi floor candidate configuration and review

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
