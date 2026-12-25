# SpiceTray — Canonical mechanical design specification

**Design baseline:** V13.6 | **Status:** geometry-review candidate; V13.6 Fusion execution and printing approval pending.

## 1. Authority and maintenance

This document is the cumulative authority for mechanical design intent and geometry. It must be sufficient for an independent CAD implementation, subject to explicitly identified open decisions. It supersedes historical handoffs for current design intent, but does not establish that the code or physical part conforms.

- `src/config.py` implements the dimensions specified here; derived values must be calculated from their inputs.
- `AGENTS.md` governs development workflow and architecture.
- `docs/HANDOFF.md` reports implementation, deviations, tests and open questions; it must not be the sole repository of any current mechanical requirement.
- `docs/CHANGELOG.md` and `docs/versions/` preserve history.
- At each iteration update this specification and configuration together. Record changed values, rationale, status and validation evidence. Do not discard unchanged requirements when updating it.
- If code, specification or a new instruction conflicts, report the conflict; do not silently resolve it. Explicit new user decisions take precedence and must be incorporated here.
- Keep CAD construction methods separate from required geometry. An alternative implementation is acceptable if it produces equivalent geometry and meets acceptance criteria.

Status notation: **R** = requested requirement; **P** = provisional design input or current implementation choice; **D** = derived value; **A** = assumption requiring confirmation; **O** = unresolved. None implies physical validation.

## 2. Purpose and design principles

A lightweight, rigid, removable three-layer spice storage system for a tote. Bottles lie horizontally in four continuous longitudinal swim lanes per layer. Mixed bottle lengths may share lanes, with no fixed transverse bottle compartments. All three layers and all six printed halves are interchangeable. Favor material-efficient milk-crate-style lattice, continuous structural load paths, easy bottle access, and uncomplicated FDM printing. Prioritize practical fit and rigidity over maximizing nominal opening area. Preserve the ability to lift layers with straps.

The half-tray format accommodates the existing printer (Ender 3 V2 Neo, nominal 0.4 mm nozzle); verify actual build-plate fit including brim before printing. The final attachment and stacking mechanisms are not yet designed.

## 3. Coordinate system and assembly

All lengths are millimeters unless stated otherwise. For the reference half, X runs from the exterior end (0) to the mating face (170.325); Y runs across the width (0 to 222.25); Z runs upward from the flat printing surface (0). Only the two exterior-end plan corners of a half are rounded; seam corners remain square. Assemble the second identical half by rotating 180 degrees about Z and translating to occupy the other half of the full footprint. In assembled coordinates the equivalent point mapping is `(x,y,z) -> (340.65-x,222.25-y,z)`. No reflection or handed part is required.

## 4. Master parameter register

| Parameter | Value | Status |
|---|---:|---|
| Assembled length | 340.65 | R |
| Assembled width | 222.25 | R, fit unverified |
| Half length | 170.325 | D |
| Number of layers / halves per layer | 3 / 2 | R |
| Lane count | 4 | R |
| Available tote height | 159.125 | A, derived from prototype measurement |
| Reserved lid clearance | 6 | R |
| Layer pitch | (159.125-6)/3 = 51.0416667 | D |
| Current exterior wall top Z | 46 | P, unresolved discrepancy |
| Nominal side/end wall thickness | 3 / 3 | R |
| Exterior corner radius | 10 | P |
| Inner corner radius below / at upper rail | 7 / 6 | D |
| Protected wall end-zone length | 14 | P |
| Upper rail height / total thickness | 5 / 4 | R / retained |
| Upper rail inward thickening | 1 | P |
| Strap reinforcement width / Z limits / profile radius | 34 / 30..46 / 5 | P |
| Strap reinforcement wall-junction blend radius | 0.5 | P, Fusion verification pending |
| Lower rail height / nominal wall thickness | 7.5 / 3 | P |
| Interior divider thickness | 2.5 | P |
| Divider height above lattice | 20 | R |
| Divider base fillet radius | 5 | R, clearance review pending |
| Perimeter base inward extension beyond wall | 5.05 | P, includes 0.05 CAD allowance |
| Perforation minimum ligament | 4 between openings | R |
| Other wall field margin from base fillets and upper rail | 3 | P |
| Divider solid top rail | at least 3 | R |
| Interior divider solid base width | 12.5 | D |
| Raised divider end flat / transition length | 5 / 30 | P |
| Floor lattice rib width / depth | 3 / 7.5 | R |
| Floor lattice clear square opening (normal to ribs) | 16.5 | R |
| Floor opening internal corner radius | 1 | R |
| Floor lattice angle families | +45 / -45 degrees | R |
| Perpendicular rib pitch | 19.5 | D |
| Axis-coordinate pitch | 19.5 sqrt(2) = 27.5772 | D |
| Wall perforations | circular, 8-19 diameter in current layout | P |
| Seam beam length / width / depth per half | 6 / 222.25 / 7.5 | P |
| Strap slot length / height / corner radius | 24 / 6 / 2.5 | P, retained |
| Strap slot Z limits | 35..41 | P |
| Strap slot X center / sides per half | 30 / both | P |
| Nominal join overlap | 0.05 where needed | P, CAD implementation |
| Maximum assumed bottle cross-sectional width/diameter | 41.275 | A |
| Longest measured bottle length | 133.35 | R, inventory reference |
| Nominal clear lane width | 52.1875 | D |
| Minimum lane width at fillet floor | 42.1375 outer; 42.1875 inner | D |
| Nominal lower clear lane length | 334.65 | D |
| Straight clear length at upper rail | 332.65 | D |
| Pitch-derived vertical bottle clearance | 43.5416667 | D |

Do not treat the 0.05 CAD overlap as a manufacturing tolerance. Dimensional, assembly, insertion and printer compensation tolerances remain open; do not invent approved values.

## 5. Vertical budget

The pitch is the complete repeating layer budget, including future stacking engagement. Floor top is Z=7.5; normal divider top is Z=27.5. Exterior walls and raised divider ends share the same top Z=46 in the current implementation. Earlier reports stated 48 mm overall height; the active V13.3.1 source instead used `FLOOR=0`, `DEPTH=46`. Retain 46 pending review, not as a newly approved height.

At pitch 51.0416667 the underside of the next layer is 43.5416667 above the floor. The assumed 41.275 bottle leaves 2.2666667 vertical clearance. Three wall envelopes reach Z=148.0833333, leaving 11.0416667 to the assumed tote boundary; this is not a verified lid or strap clearance. The nominal 6 mm lid reserve remains a design constraint. Verify the complete loaded stack, not just walls.

## 6. Swim lanes and structural dividers

Four equal nominal lanes between 3 mm exterior walls and three 2.5 mm interior dividers. Clear width = `(222.25-2*3-3*2.5)/4 = 52.1875`. Divider centerlines are Y=56.4375, 111.125 and 165.8125. Lane centerlines are Y=29.09375, 83.78125, 138.46875 and 193.15625. No transverse dividers or raised seam obstruction.

Each interior divider is a continuous structural beam: a solid 12.5-wide base centered on the divider from Z=0 to 7.5, a 2.5-wide vertical wall rising to Z=27.5, and concave R5 quarter-circle transitions from each wall face to the floor. The fillet outer edges are 5 mm beyond the wall faces at Z=7.5; extend these edges vertically to Z=0. No floor openings penetrate the base. Exterior walls have an inward R5 transition around both end corners and the full end wall, over a continuous full-depth U-shaped base. The base extends 5.05 inward from the inner wall face; its concentric inner corner radius is 1.95. The additional 0.05 is a CAD overlap, not a tolerance. Verify fillet success and continuous solid joins in Fusion.

At the exterior end of each half, each divider rises to the same top Z as the end-wall rail. From the end-wall inner face X=3 to X=8, the top is horizontal at Z=46. From X=8 to X=38, use two tangent circular arcs transitioning to Z=27.5, horizontal at both ends. The arcs have radius 16.787162; centers (8,29.212838) and (38,44.287162). No raised feature at the mating seam. Maintain nominal divider thickness and base fillets. The raised ends stiffen the end wall without creating length compartments.

The straight section has eight circular through-openings per divider, identical across all three. Absolute `(X,Z,radius)` triples are `(48,20,4), (62,20,4.5), (79,20.5,4), (94,20,4.5), (110,20,4), (125,20,4.5), (141,20.5,4), (155,20,4.5)`. The circles are 8 or 9 mm diameter; vertical variation is limited by the protected 9 mm field Z=15.5..24.5. The raised transition X<=38, seam beam X>=164.325, R5 bases through Z=12.5, and top rail Z>=24.5 remain solid. Circular tops may need bridging or support; inspect the slicer only after the current visual-review gate.

## 7. Floor lattice

Open through-hole floor, no continuous skin. Begin with a separate 7.5 mm solid slab and subtract rounded square/diamond openings. Two intersecting families of nominal 3 mm wide ribs remain at +45 and -45 degrees in XY. Openings have nominal 16.5 mm square sides measured perpendicular to ribs before corner rounding, with R1 internal corners; clear width remains 16.5 along the straight sides and the material becomes thicker near rounded corners. Center the pattern about both half-footprint centerlines, with a rib intersection at the center. Rib centerline equations:

`x-cx +/- (y-cy) = k * 19.5 * sqrt(2)` for integer k, where `cx=85.1625`, `cy=111.125`.

Generate all opening profiles intersecting the rectangular footprint, including partial boundary cells, before clipping against the rounded slab. For V13.6 this produces 128 candidate profiles, including any that do not intersect the rounded slab itself. The cut is restricted to that separate slab; subsequently join it to the existing protected perimeter, divider bases and seam beam. The underlying pattern is mirror-symmetric about both centerlines and compatible with 180-degree assembly. Protected regions alter visible openings. Do not omit partial cells or leave unintended oversized holes, isolated ribs or disconnected fragments. Floor underside remains flat at Z=0. All ribs must connect to continuous perimeter, divider bases or seam beam through solid joints. Fusion must verify the cut, join and one-body result.

## 8. Perimeter, wall lattice and corners

Continuous exterior walls on both longitudinal sides and the exterior end, with no full-height wall at the mating face. Nominal wall thickness 3. Exterior plan corner radius R10, concentric inner radius R7 below upper rail and R6 at the rail. Use solid locally reinforced corner posts; protect 14 mm end zones of each wall opening field. Preserve solid material around strap slots and seam posts. Exact post footprint beyond these dimensions remains to be documented/verified.

Upper rail: continuous around the exterior perimeter, Z=41..46, total thickness 4 (1 mm inward thickening). Lower rail: Z=0..7.5, nominal wall thickness 3 plus local base beams. Both rails must join continuously through corners; raised divider ends connect to the end-wall upper rail. At each strap slot, add a 34-wide, Z=30..46, R5 rounded XZ patch, with the same 4 mm total thickness as the rail; blend its reentrant perimeter into the nominal wall using R0.5. The patch extends X=13..47 and joins the upper rail. The patch/fillet and slot structural performance require Fusion and physical review.

V13.6 retains circular openings, superseding wall diamonds, proposed triangular trusses, uniform end circles and elongated divider openings. Each pair of openings has at least 4 mm ligament. Nominal requested diameters are 8-30 where space permits; the current layout uses 8-19. Preserve the upper/lower rails, R5 fillets, 14 mm corner and seam posts, strap material, raised divider transitions, and at least 3 mm additional clearance beside end-wall divider faces. Treat each end lane as an independent zone. Prioritize intentional appearance, not an opening-area or volume target.

For each sidewall, absolute `(X,Z,radius)` triples are `(22,21,4.5), (40,21.7,4), (61,27.5,9.5), (84,25,8), (105,29,7), (126,26,9), (149,29,7)`. Both sides use the same positions. Allowed field is Z=15.5..38 and X=14..156.325. Before the R0.5 blend, each circle is at least 4 mm from the bounding rectangle X=13..47, Z=30..46 of the strap patch. The added blend can extend up to 0.5 mm beyond that rectangle; the actual blend and remaining margin must be inspected in Fusion.

End-wall absolute `(Y,Z,radius)` triples, in lane order, are `(19.09375,22,4.5), (39.09375,28,8), (72.78125,29,8), (92.78125,23,6), (129.46875,25,7), (149.46875,28,8), (183.15625,27,8), (203.15625,22,4.5)`. The lane's permitted field is clamped to 14..208.25 and to 4 mm inside its divider-facing boundaries. These rules and the divider triples above specify the reproducible patterns. Each cut passes through the nominal 3 mm wall.

Strap slots: one on each side per half, X center 30, Z=35..41, 24 x 6 rounded rectangles, R2.5. Each side cut depth is 4.3 mm inward from its outer wall plane, through the 4 mm upper rail. Preserve solid surrounding reinforcement and usable webbing path; physical strap fit remains unverified.

## 9. Mating seam and future assembly

Each half has a solid transverse beam X=164.325..170.325, Y=0..222.25, Z=0..7.5. Two halves form a 12 mm wide band when flush. Beam top is flush with lattice and underside flat. No openings or raised obstructions. Connect all divider bases, exterior walls and intersecting ribs directly to the beam. Remove all dovetails, recesses and protrusions associated with the old system. No attachment holes or recesses yet. The unfastened seam is not a proven structural joint. Replacement mechanical attachment and stacking engagement are explicitly deferred; preserve identical halves and the vertical budget.

## 10. Bottle envelope and inventory

Use round, square and octagonal cross-sections, with provisional maximum width/diameter 41.275; the current ghost octagon is inscribed in a 41.275 diameter circle, not evidence that actual octagonal bottles fit. Verify actual smallest usable cross-sectional orientation and insertion/removal path. Include the longest measured bottle (133.35). Inventory lengths in inches with quantities: 2.125 (7), 2.25 (5), 3.25 (1), 4 (3), 4.125 (7), 4.25 (4), 4.5 (6), 4.625 (5), 5 (1), 5.125 (1), 5.25 (1). Total 41. Inventory is representative, not a fixed compartment specification. Verify an actual lane-by-lane packing arrangement before claiming capacity; aggregate length alone is insufficient.

Nominal lateral clearance for a centered 41.275 bottle is 5.45625 per side. At floor level the outer lane is at least 42.1375 wide, leaving 0.43125 per side for a centered square; inner lanes are 42.1875. These are review issues, not accepted manufacturing tolerances. The continuous end base reduces central-lane clear length at Z=7.5 to 324.55, versus 334.65 between nominal end walls; curved fillets and rounded corners make the usable envelope height- and position-dependent. Upper rail straight clear length is 332.65. Current analytic estimate for a centered square in an outer lane at upper-rail elevation is 332.246 after corner effects. Verify round, square and octagonal envelopes in CAD and physically; do not silently reduce fillets or move walls.

## 11. Manufacturing and implementation constraints

Target FDM, flat underside, no support where practical. Floor rib angle is in XY and does not itself imply an overhang; vertical wall lattice and upper rails require slicer review. Preliminary slicer starting point (not approved production settings): 0.2 mm layer height, 4 wall loops, 15% gyroid, 4 top/bottom layers. Verify thin ribs, bridges, perimeter continuity, build plate and brim fit. Favor efficient geometry and material use; no stiffness or print-time claim without evidence.

Protected structure (rails, posts, divider bases/fillets, raised ends, strap reinforcement, seam beam) is generated separately from the perforated floor slab. Cut the slab with the protected body excluded, then combine the slab and protected structure. Use positive overlap where needed; avoid point-only or edge-only joins. Intended result: exactly one connected solid body per printable half.

## 12. Acceptance and review gates

Before approving geometry, verify in CAD: dimensions and coordinate placement; one connected solid per half; no missing ribs, stray corner fragments or unintended openings; continuous rails and divider bases; symmetric lattice and flush seam under rotation; correct raised-end tangency and shared top Z; no dovetails; bottle insertion and clearance including fillets, corners and straps; no interference between stacked layers. Before printing, verify tote dimensions, loaded stack, attachment/stacking design, tolerances, slicer preview and user approval. Physical prototype must establish rigidity, especially torsion and seam behavior, fit and usability.

## 13. Open decisions and evidence

- Tote width: historical visualization used 215.9, smaller than the proposed 222.25 tray; actual usable width and taper must be measured. Historical length 349.25 also needs fit confirmation.
- Resolve 46 vs 48 wall height and final stacking engagement/lid/strap budget.
- Confirm maximum bottle cross-section and practical insertion tolerances; assess square-bottle fillet clearance.
- Review corner-post thickness, seam beam reinforcement, attachment hardware and stacking mechanism.
- User reports V13.4 and V13.5 were generated and visually reviewed in Fusion. V13.6 Fusion generation, body count, new fillet continuity, fit, slicer and physical tests remain unverified.
- Current milestone: Fusion visual review only. Do not slice or print yet.

## 14. Development visualization and diagnostics

Default `PART='half'`; retain `assembled` and `stacked` modes, with stack instances at Z=0, pitch and twice pitch. Optional ghost bottles show mixed lengths and cross-sections. Preserve native progress, cancellation between operations, elapsed time, safe approval-based cleanup of marked unsaved generated drafts only, and persistent logs (`logs/SpiceTray.log`, `logs/SpiceTray.previous.log`). Fit/recenter viewport after major stages while preserving orientation. These are workflow requirements, not mechanical dimensions; maintain detailed implementation guidance in AGENTS.md.

## 15. Source basis

Consolidated from the supplied V13.4 specification and subsequent V13.5 and V13.6 user steering. Earlier reports remain historical; keep this document cumulative as decisions change.
