# SpiceTray V13.1 Coordination Handoff

## 1. Current version and implementation status
V13.1 geometry cycle complete for the active project.

Implemented:
- 340.65 mm assembled length and 222.25 mm assembled width.
- 15 mm exterior corner radius, limited to the two exterior ends of the assembled pair.
- 3 mm nominal wall and 3 mm end-wall thickness.
- 115 mm actual unobstructed outer-row bottle clearance.
- 112.52 mm mock bottles in the outer longitudinal rows.
- Maximum calculated middle-row bottle length of 70.65 mm.
- No continuous 2 mm floor; open 3 mm x 5 mm rib lattice.
- 16.5 mm lattice clear openings.
- End-wall ridges and divider-aligned gussets.
- 180-degree identical interchangeable half geometry.
- Preserved existing dovetails.

No alternate hardware is implemented. No Fusion runtime, slicer, volume, or physical print validation
has been performed.

## 2. Source files and responsibilities
- `SpiceTray.py`: preserved Fusion entry point and private package loader.
- `SpiceTray.manifest`: preserved manifest.
- `src/config.py`: millimeter configuration and derived dimensions.
- `src/model.py`: Fusion sketch/extrusion and unit boundary helpers.
- `src/assembly/layer.py`: half and assembled tray geometry.
- `src/assembly/legacy_tray.py`: legacy standalone tray body.
- `src/geometry/lattice.py`: wall openings and through-hole floor lattice.
- `src/geometry/stacking.py`: legacy stacking geometry, disabled.
- `src/geometry/handles.py`: legacy handle geometry, disabled.
- `src/utils/units.py`: millimeter-to-centimeter support.
- `AGENTS.md`: persistent coding and validation instructions.
- `docs/DESIGN_STATE.md`: mechanical design authority.
- `docs/CHANGELOG.md`: chronological record.

## 3. Changed parameters
| Parameter | V13.1 value | Unit | Status |
|---|---:|---|---|
| `ASSEMBLED_LENGTH` | 340.65 | mm | provisionally approved |
| `ASSEMBLED_WIDTH` | 222.25 | mm | provisionally approved |
| `CORNER_RADIUS` | 15.0 | mm | provisionally approved |
| `LAYER_WALL` | 3.0 | mm | provisionally approved |
| `END_WALL_THICKNESS` | 3.0 | mm | calculated |
| `OUTER_ROW_CLEAR_LENGTH` | 115.0 | mm | approved actual clear target |
| `END_WALL_RIDGE_DEPTH` | 5.0 | mm | proposed |
| `MIDDLE_ROW_DIVIDER_GUSSET_DEPTH` | 12.0 | mm | proposed |
| `OUTER_ROW_SECTION_SPAN` | 135.0 | mm | derived |
| `MIDDLE_ROW_CLEAR_LENGTH` | 70.65 | mm | calculated maximum |
| `SECTION_LENGTHS` | (135.0,70.65,135.0) | mm | calculated |
| `COMPARTMENT_CLEAR_WIDTH` | 52.0625 | mm | exact calculated |
| `RIB_WIDTH` | 3.0 | mm | approved |
| `RIB_DEPTH` | 5.0 | mm | approved |
| `FLOOR_CLEAR_OPENING` | 16.5 | mm | provisionally approved |
| `FLOOR` | 2.0 | mm | legacy value only; no continuous floor |

The middle mock bottle length is no longer 112.52 mm. It is set to 70.65 mm.

## 4. Complete current parameter table
| Parameter | Value | Unit |
|---|---:|---|
| `ASSEMBLED_LENGTH` | 340.65 | mm |
| `ASSEMBLED_WIDTH` | 222.25 | mm |
| `HALF_LENGTH` | 170.325 | mm |
| `DEPTH` | 46.0 | mm |
| `LAYER_WALL` | 3.0 | mm |
| `HALF_END_WALL` | 3.0 | mm |
| `CORNER_RADIUS` | 15.0 | mm |
| `TOP_RAIL` | 12.0 | mm |
| `BOTTOM_RAIL` | 7.0 | mm |
| `RAIL_EXTRA` | 1.0 | mm |
| `RAIL_FLAT` | 3.0 | mm |
| `DIVIDER_HEIGHT` | 12.0 | mm |
| `DIVIDER_THICKNESS` | 1.5 | mm |
| `BOTTLE_DIVIDER` | 2.0 | mm |
| `SPINE_WIDTH` | 4.0 | mm |
| `RIB_WIDTH` | 3.0 | mm |
| `RIB_DEPTH` | 5.0 | mm |
| `FLOOR_CLEAR_OPENING` | 16.5 | mm |
| `END_WALL_RIDGE_HEIGHT` | 6.0 | mm |
| `END_WALL_RIDGE_DEPTH` | 5.0 | mm |
| `GUSSET_HEIGHT` | 7.0 | mm |
| `GUSSET_DEPTH` | 12.0 | mm |
| `MOCK_DIAMETER` | 41.275 | mm |
| `MOCK_LENGTHS` | (112.52,70.65,112.52) | mm |
| `BOTTLE_OPACITY` | 0.30 | fraction |
| `TOTE_LENGTH` | 349.25 | mm |
| `TOTE_WIDTH` | 215.90 | mm, assumed |
| `TOTE_HEIGHT` | 155.0 | mm, assumed |

## 5. Overall and half-tray dimensions
- Assembled length: 340.65 mm.
- Assembled width: 222.25 mm.
- Single half length: 170.325 mm.
- Single half width: 222.25 mm.
- Calculated model height: 48 mm.
- Corner rounding is applied to the exterior X=0 end in the half model. The mating X=L seam
  remains square. Mirroring the identical half by 180 degrees produces four rounded assembled
  exterior corners and two square mating faces.

## 6. Exact compartment dimensions
The transverse width is calculated from:

`222.25 - 2*3.0 - 2*2.0 - 4.0 = 208.25 mm`

Four equal clear bays:

`208.25 / 4 = 52.0625 mm`

Each compartment therefore has:
- Clear width: 52.0625 mm.
- Nominal 41.275 mm mock bottle diameter.
- Nominal lateral margin: `(52.0625 - 41.275) / 2 = 5.39375 mm` per side.

Outer row actual clearance:

`3 mm end wall + 5 mm end ridge + 115 mm unobstructed length + 12 mm divider gusset`

The usable outer-row length is 115 mm between the ridge inner face and the gusset inner face.
The 112.52 mm mock bottles therefore fit with 2.48 mm longitudinal clearance.

Middle row maximum:

`340.65 - 2*(3 + 5 + 115 + 12) = 70.65 mm`

This is the unobstructed assembled center length after both end-wall/ridge allowances and
both divider-gusset allowances.

## 7. Floor, wall, rail, divider, and gusset dimensions
- Continuous floor skin removed.
- Rib width: 3.0 mm.
- Rib depth: 5.0 mm upward from z=0.
- Clear openings: 16.5 mm.
- Perimeter ribs and rails provide local attachment.
- Side/end walls: 3.0 mm nominal.
- Upper rail: 12.0 mm.
- Lower rail: 7.0 mm.
- Internal divider height: 12.0 mm above floor.
- End-wall ridge: 5.0 mm inward, 6.0 mm high.
- Gussets: 12.0 mm deep, 7.0 mm high; aligned with divider intersections.
- Dividers and rails remain local solid structural areas.

## 8. Floor lattice open-area percentage
For the half-footprint lattice field:
- Field width: `170.325 - 2*3 = 164.325 mm`.
- Field height: `222.25 - 2*3 = 216.250 mm`.
- Field area: `35535.28125 mm2`.
- Repeating pitch: `16.5 + 3 = 19.5 mm`.
- Full 16.5 mm openings along X: 8.
- Full 16.5 mm openings along Y: 10.
- Open area: `8*10*16.5*16.5 = 21780 mm2`.
- Open-area percentage: `21780/35535.28125*100 = 61.2912 percent`.

This is a geometric grid estimate; rib intersections and perimeter effects are not included in
the open count. It is not a Fusion volume measurement.

## 9. Vertical space budget
Measured V12 clearance above prototype: `111.125 mm`.
V12 prototype/model height: `48 mm`.

Available height to the usable upper boundary:

`111.125 + 48 = 159.125 mm`

Three V13.1 layers at 48 mm each require `144 mm`.
Residual height: `15.125 mm`.

The residual should retain lid clearance, stacking engagement, and strap clearance. No final
stacking geometry has been selected.

## 10. Lifting strap slot verification
Static geometry parameters:
- Slot length: 24 mm.
- Slot height: 6 mm.
- Corner radius: 2.5 mm.
- Through depth: wall plus rail extra plus 0.3 mm.
- Current slot center: X=30 mm.
- Height window: Z=37-43 mm.

The slot does not intersect the 48 mm model top/bottom envelope and reaches through the sidewall
in the current single-half implementation. Staggering occurs through 180-degree assembly rotation.
Fusion profile execution and webbing clearance remain unvalidated.

## 11. Mechanical connection alternatives
### A. Horizontal steel alignment dowels with retaining screws
- Dowels: M6 or 6 mm hardened stainless pins, 30-40 mm engagement across the assembled seam.
- Retaining screws: M4 x 16-20 mm countersunk or socket-head screws.
- Plastic: 8-12 mm minimum local boss diameter and 12 mm minimum edge spacing.
- Procedure: Seat dowels into one half, place second half, insert screws into opposite half/recess.
- Load path: Pins resist lateral shear and rotation; screws clamp the split faces.
- Tool access: Socket/driver reaches from top or seam face; leave screw heads recessed.
- Printability: Sleeves/bosses should be horizontal or bridged minimally.
- Interference: Keep two pins on the sidewall envelope and outside bottle/lattice fields.

### B. Recessed underside metal joining plates
- Plate: 25-40 mm long, 15-20 mm wide, 2 mm thick 304 steel.
- Fasteners: M4 machine screws, 12-16 mm nominal length.
- Captive nuts: M4 square/hex nuts or threaded inserts sized to 6-8 mm wide boss pockets.
- Plastic: 6-8 mm solid boss thickness plus 2 mm plate recess.
- Procedure: Bed plate in a removable recess, add captive nuts or nuts in square pockets, lower
  halves together, and tighten from below.
- Load path: Plate distributes clamp and shear at two localized seam zones.
- Tool access: Screwdriver from underside; four-way or recessed access must remain unobstructed.
- Printability: Recessed pockets require a flat underside and may add local supports.
- Interference: Plate recess must stay outside bottles and lattice clear holes.

### C. Existing dovetails with localized reinforcement
- Retain V12 male/female dovetail proportions.
- Reinforce with 10-12 mm deep local sidewall bosses and 6-8 mm end ribs.
- Plastic: 6-10 mm at each dovetail and 3 mm nominal wall elsewhere.
- Procedure: Rotate/slide halves together along the existing seam direction, then inspect end slack.
- Load path: Dovetail faces carry shear and vertical locating loads; bosses prevent local crush.
- Tool access: No separate fastener tool; visual inspection only.
- Printability: Existing dovetails remain geometrically sloped but are not Fusion-validated.
- Interference: Reinforcement must remain in the sidewall envelope and below/away from bottle clear
  volumes.

No option is implemented. All proposed hardware remains removable and no epoxy or heat-set embedding
is used.

## 12. Mechanical connection status
Existing dovetails remain enabled. Steel pin, joining plate, and screw/nut geometry are not added.
Identical halves and 180-degree rotation remain unchanged.

## 13. Files modified
- `src/config.py`
- `src/model.py`
- `src/assembly/layer.py`
- `src/assembly/legacy_tray.py`
- `src/geometry/lattice.py`
- `src/geometry/stacking.py`
- `src/geometry/handles.py`
- `src/geometry/__init__.py`
- `src/assembly/__init__.py`
- `src/utils/units.py`
- `SpiceTray.py`
- `AGENTS.md`
- `docs/DESIGN_STATE.md`
- `docs/HANDOFF.md`
- `docs/CHANGELOG.md`

## 14. Validation performed
- Python compileall passed using the cached runtime.
- Configuration derivations passed as a static Python calculation.
- Exact width: 52.0625 mm.
- Middle usable length: 70.65 mm.
- Floor field area: 35535.28125 mm2.
- Floor open area: 21780 mm2.
- Floor open percentage: 61.2912 percent.
- No Fusion runtime, slicer, volume, or print validation performed.

## 15. Geometry conflicts and unresolved questions
- Confirm that the 115 mm value is required at the actual ridge/gusset-facing envelope.
- Confirm whether 70.65 mm middle clearance is acceptable.
- Confirm that the 12 mm divider gussets do not over-intrude into usable compartments.
- Confirm the modeled tote width remains 215.90 mm versus the 222.25 mm tray.
- Confirm whether 15 mm corner rounding should be implemented as vertical edge radius only.
- Approve a final corner-rounding sketch/fillet method after Fusion review.
- Approve a final connection alternative and hardware dimensions.
- Confirm stacking gap, lid clearance, strap clearance, and bottle-overlap constraints.

## 16. Recommended physical measurements and prototype tests
No printing yet. Perform Fusion section and feature-profile review first.

After geometry review:
- Verify all four exterior corners and square seam faces.
- Measure bottle-clear width from wall/divider faces.
- Measure bottle-clear outer length with mock 112.52 mm bottle.
- Measure middle-row mock fit.
- Inspect lattice profile in a thin slab or straight section.
- Verify the 24x6 mm lifting slots in actual sidewall geometry.
- Measure tote lid clearance and strap path.
- Reserve 15.125 mm for the complete three-layer/lid/strap assembly.
