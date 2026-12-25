# SpiceTray — Canonical mechanical design specification

**Design baseline:** V14.0 | **Status:** first modular geometry-review candidate. A Fusion
generation attempt stopped at perimeter-base edge selection; the selector is corrected, but
the updated model has not yet been rerun. Fit approval, slicing and physical testing are
pending.

## 1. Authority and status

This is the cumulative authority for current mechanical intent, dimensions and reproducible
geometry rules. `src/config.py` is the implementation parameter source; derived values must
be calculated from its inputs. `AGENTS.md` governs code architecture and validation.
`docs/HANDOFF.md` records implementation state, deviations and evidence. Historical designs
are archived under `docs/versions/`; V13.6 is preserved in Git as commit `4097024`.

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
the assembly; each remains a separate Fusion component for individual selection/export.

Proposed assembly order: join the base halves; slide the two end panels and side panels down
into their separate corner-column grooves and bottom slots; slide the three divider panels
per lane down into their foundation slots and endwall grooves; apply adhesive after dry-fit.
The order is a design rule, not a validated insertion simulation. No corner dovetails are
used. Butterfly keys remain an optional future joining/decorative feature and are not
generated in this iteration.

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
| Corner columns | 14 x 14 x 42 above floor | P |
| Base perimeter inward extension | 5.05 | P, includes 0.05 CAD overlap |
| Perimeter and divider foundation fillets | R5 | R, retained |
| Divider foundation width | 12.5 | D |
| Floor lattice rib width / perpendicular clear opening | 3.0 / 16.5 | R, retained |
| Floor opening internal corner radius | R1 | R, retained |
| Lattice rib directions / perpendicular pitch | +45/-45 degrees / 19.5 | R / D |
| Axis-coordinate lattice pitch | `19.5*sqrt(2)` = 27.5772 | D |
| Base seam beam per half | 6 x 222.25 x 4 | P, retained |
| Assembled seam band | 12 wide | D |
| Finger tenon width / pitch / vertical depth | 8 / 22 / 4 | P |
| Finger-slot clearance | 0.25 per side | P |
| Side/end corner groove clearance | 0.25 total width | P |
| Divider receiver width | 2.7 = 2.5 + 0.2 | R, initial |
| Endwall local receiver thickness | 5.0 | R, initial |
| Endwall receiver transition blend | R0.5 | P |
| Panel sections per longitudinal wall | 3 | R, first iteration |
| Side panel joint break fractions | 0.3133 / 0.6867 of clear run | P |
| Divider panel joint break fractions | 0.3695 / 0.6305 of clear run | P |
| Side panel upper sweep depth | 8.0 | P |
| Side panel sweep rule | `42 - 8*sin(pi*x/L)^2` | P |
| Panel bottom rail height | 8.0 | P |
| Side/end upper rail heights | 4.0 / 8.0 | P |
| Side Voronoi sites / rows | 5 / 3 | P |
| End Voronoi sites per lane / rows | 2 / 2 | P |
| Voronoi jitter / centroid inset ratio | 0.2 / 0.95 | P |
| Voronoi minimum ligament | 4.0 | P |
| Voronoi deterministic seed | 140 | P |
| Strap slot per outer section / side | 24 x 6, R2.5 | P, retained function |
| Strap slot global Z | 35..41 | P |
| Strap reinforcement width / Z | 34 / 30..46 | P |
| Reinforced panel thickness at strap | 4.0 | P |
| Main divider upper Z / raised end Z | 27.5 / 46.0 | P, retained absolute profile |
| Divider transition horizontal span | 30, from X=8 to X=38 | P |

`src/config.py` keeps floor, panel, finger, receiver, column, fillet, sweep, Voronoi,
structural support, segmentation, overall size and visualization inputs independently
configurable. Derived groove width is not an independent tolerance: it is divider thickness
plus the configured receiver clearance.

## 4. Base and lattice

Retain the V13.6 centered diamond lattice and existing 3 mm rib geometry, changing only the
floor depth from 7.5 to 4 mm. The floor is through-open, with no continuous skin. Generate
the same rounded diamond opening candidates centered on both half-footprint centerlines,
including partial boundary cells, then cut only the lattice slab and join it to the protected
perimeter, divider foundations, corner columns and seam beam. The lattice remains symmetric
under both centerline reflections and 180-degree half rotation. No opening-area percentage
or material volume is calculated.

Retain the continuous R5 concave perimeter transition, the R5 swim-lane foundation fillets,
12.5 mm divider foundations and 5.05 mm perimeter inward extension. Bottom finger receivers
are cut through the 4 mm floor inside those reinforced strips; the resting plane remains
Z=4 with no raised receiver surface. Base-side receiver cuts are 3.25 mm wide in the panel
thickness direction. At the exterior corner columns, side and end channels occupy distinct,
perpendicular regions. At the center seam, longitudinal receiver channels pass through the
seam columns so the bridge panels can span both halves.

Corner columns join the protected base and extend from Z=3.95 to Z=46, with 0.05 mm overlap
at the floor join. At the two exterior rounded corners, the column profile follows the
existing R10 plan boundary. Verify the resulting single connected solid, fillet continuity,
groove openings and all receiver alignment in Fusion.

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
or tray width. Measure the actual tote's usable width, taper and length before changing the
tray envelope or claiming fit.

## 6. Corner columns and sidewall panels

Each 14 x 14 mm corner column has a vertical rectangular groove for the side panel and a
perpendicular groove for the end panel. Groove width is the corresponding panel thickness
plus 0.25 mm total clearance. Panels descend along Z; channels are not dovetails. Permanent
retention is adhesive after a successful dry assembly.

Sidewall panels are separate, printable components, with bottom 8 mm finger tenons on a
22 mm pitch, 4 mm vertical engagement, and configurable 0.25 mm clearance per side. Their
integrated upper edge follows the 8 mm downward parabolic sweep per panel section. Full-height
ends, corner tongues and local strap regions are retained. The upper profile does not raise
the base or reduce the nominal 42 mm full-height enclosure.

Each side's 24 x 6 mm R2.5 strap slot is positioned at global X=30 on the first half and at
its 180-degree counterpart on the other half, Z=35..41. The panel has a rounded 34 x 16 mm
local patch spanning global Z=30..46, thickened locally from 3 to 4 mm. Voronoi openings
intersecting the patch or its 4 mm structural margin are omitted. Webbing path, stress and
clearance still require physical review.

For a reproducible organic pattern, create 5 x 3 sites in local panel field
`X=12..(panel length-12), Y=8..32` at current settings. The vertical field bounds derive
from the configurable bottom and upper rail heights, side swoop depth and ligament margin.
Apply deterministic bounded jitter (0.2 cell size,
seed 140), form nearest-site Voronoi cells by half-plane clipping, inset each shared
bisector by 2 mm on both adjacent cells, and contract remaining vertices by 0.95 about the
cell centroid. This establishes at least 4 mm between neighboring openings before further
contraction. Check opening closure, rails, strap patch margins and minimum ligaments in
Fusion; the polygon pattern is a first visual pass, not an optimized stress lattice.

## 7. Endwall panels and dividers

End panels span between the corner columns, with bottom fingers matching base slots. Their
three divider receivers are centered on the divider centerlines, are 2.7 mm wide, open from
the upper edge down to 4 mm above the panel bottom, and pass through a locally reinforced
5 mm wall thickness. Each receiver is formed by a 5 mm wide local thickening, with 0.05 mm
overlap into the nominal wall. Endwall Voronoi sites are generated independently inside
each lane, with the same deterministic jitter, 4 mm ligament and 0.95 cell contraction;
the 5 mm receiver strips and 4 mm surrounding margin stay solid.

Three separate divider walls preserve the V13.6 raised end and swooping transition profile.
The panel baseline is Z=4; the main divider top remains at absolute Z=27.5 and each raised
end reaches Z=46. From the end-wall face X=3 to X=8 the top is horizontal, followed by the
existing two tangent circular arcs over 30 mm, ending at X=38 and Z=27.5. The arc shape is
sampled into short straight segments in this first Fusion sketch; visual deviation from the
exact V13.6 arcs must be checked.

Divider bottoms use rectangular 8 x 4 mm tenons on the common 22 mm pitch, seated in the
radiused foundation slots. Divider ends extend 5 mm through the 5 mm endwall receiver
thickness. The matching groove width is 2.7 mm (2.5 mm nominal panel plus 0.2 mm total
clearance). Existing circular divider openings are retained at the V13.6 absolute X/Z
coordinates and mirrored to the opposite half; 4 mm ligaments and upper/base margins remain
required.

## 8. Staggered panel joints and assembly

The sidewall clear run is X=14..326.65. Breakpoints are calculated by fractions
`(0.3133, 0.6867)`, giving X=111.9532 and 228.6968 for the current footprint. The center
section crosses the base seam at X=170.325.

Divider panels span X=8..332.65 to enter the endwall grooves. Break fractions
`(0.3695, 0.6305)` give X=127.9582 and 212.6918. Their joints are about 16 mm offset from
the sidewall joints, and the central divider segment also crosses the base seam. These
break fractions scale with the configured tray length. The section ends are currently
butt joints held by the bottom slots/adhesive; no end-to-end interlock or butterfly key is
modeled. Confirm panel-joint strength and that insertion order does not trap a panel.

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
- Tote interior width is 6.35 mm smaller than the tray; fit fails statically.

Default `PART='assembled'` builds two rotated base halves, separate side/end/divider panel
components, ghost bottles and a ghost tote. `PART='stacked'` generates three translated
assemblies. `SHOW_EXPLODED=True` offsets panel components for an exploded view. Separate
Fusion components can be selected and exported individually; a scripted export workflow is
not implemented. View fitting and progress reporting remain enabled.

No material volume or opening percentage is calculated. Static tests do not establish
Fusion kernel success, component interference, bridge quality, printer fit, strength or
physical performance.

## 10. Manufacturing and open review gates

Target FDM with panel components printed flat in their local XY orientation. No production
slicer settings are approved. Inspect wall count, bridges, bed/brim fit, finger clearances,
receiver cuts, adhesive fit, base rigidity, strap loading, bottle removal and tote clearance.
Do not print the V14 candidate until the 2.25 mm bed overrun and 6.35 mm tote-width conflict
are resolved by measurement or a user-approved design change.

The user reports that V13.6 printed successfully and appears reasonably strong; destructive
strength testing was not performed. V14 Fusion execution, generated body count, component
alignment, insertion order, bottle/tote interference and physical behavior are unverified.
V13.6 geometry is archived in `docs/versions/V13.6.md` and preserved at Git commit
`4097024`.
