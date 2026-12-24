# SpiceTray V13.3 Coordination Handoff

## 1. Current implementation status
V13.3 geometry-review milestone implemented.

- V13.2 preserved as Git tag `V13.2`.
- One printable half remains the default.
- Four continuous swim lanes replace transverse compartments.
- 15 mm exterior corners remain.
- 3 mm nominal exterior walls remain.
- 2.5 mm structural longitudinal dividers added.
- 20 mm divider height above lattice added.
- 5 mm base fillets added to divider and exterior-wall bases.
- 7.5 mm 45-degree diamond lattice added.
- Existing dovetails retained.
- No replacement hardware or stacking geometry finalized.
- No Fusion runtime or physical print validation claimed.

## 2. Source files
- `SpiceTray.py`: preserved entry point.
- `src/config.py`: V13.3 dimensions.
- `src/model.py`: Fusion API boundary helpers.
- `src/assembly/layer.py`: swim lanes, half assembly, fillets and stacked visualization.
- `src/geometry/lattice.py`: diamond floor lattice.
- `src/geometry/stacking.py`: legacy stacking module, disabled.
- `src/utils/inventory.py`: historical inventory support.
- `docs/DESIGN_STATE.md`: mechanical design state.
- `docs/versions/V13.2.md`: preserved V13.2 report.

## 3. Complete parameter table
| Parameter | Value | Unit | Basis |
|---|---:|---|---|
| Assembled length | 340.65 | mm | Approved |
| Assembled width | 222.25 | mm | Approved |
| Half length | 170.325 | mm | Calculated |
| Exterior corner radius | 15.0 | mm | Approved |
| Exterior wall thickness | 3.0 | mm | Approved |
| Available tote height | 159.125 | mm | Measured/derived |
| Reserved lid clearance | 6.0 | mm | Approved |
| Layer pitch | 51.0417 | mm | Approved |
| Floor lattice depth | 7.5 | mm | Approved |
| Rib width | 3.0 | mm | Approved |
| Nominal clear opening | 16.5 | mm | Approved |
| Vertical bottle clearance | 43.5417 | mm | Calculated |
| Assumed maximum diameter | 41.275 | mm | Assumed/measured inventory |
| Interior divider thickness | 2.5 | mm | Provisional |
| Interior divider height | 20.0 | mm | Approved |
| Divider-base fillet radius | 5.0 | mm | Approved |
| Swim lane count | 4 | lanes | Approved |
| Layer count | 3 | layers | Approved |
| Diamond lattice rib pitch | 19.5 | mm perpendicular | Calculated |

## 4. Swim lane dimensions
The exact lane clear width is:

`(222.25 - 2×3.0 - 3×2.5) / 4 = 52.1875 mm`

- Lane clear width: 52.1875 mm.
- Lane clear length at assembled exterior ends:
  `340.65 - 2×3.0 = 334.65 mm`.
- Longitudinal divider thickness: 2.5 mm.
- Interior divider height: 20 mm above lattice top.
- Exterior perimeter walls remain full 48 mm model height.
- Nominal lateral margin for a 41.275 mm bottle:
  `(52.1875 - 41.275) / 2 = 5.45625 mm`.

Each lane is continuous across the mating seam. The dashed seam is not represented as a
physical divider.

## 5. Vertical geometry
Vertical bottle clearance is:

`51.0417 - 7.5 = 43.5417 mm`

The result is calculated rather than Fusion-verified.

- 6 mm reserved lid clearance is included in the 159.125 mm available tote height.
- 51.0417 mm is the complete layer pitch budget.
- Floor lattice depth: 7.5 mm.
- Exterior/bottle clearance above the lattice: 43.5417 mm.
- Assumed maximum bottle diameter: 41.275 mm.

No stacking engagement geometry is implemented.

## 6. Diamond floor lattice
Chosen pattern:
- +45-degree rib family at x-y=c.
- -45-degree rib family at x+y=c.
- Rib width: 3 mm.
- Rib depth: 7.5 mm.
- Rib pitch perpendicular to a rib: `16.5 + 3 = 19.5 mm`.
- Line-constant spacing: `19.5×sqrt(2) = 27.5772 mm`.
- Ribs are clipped to the half-lattice field.
- Ribs intersect and join at the longitudinal divider and wall zones.
- The flat underside remains z=0.

Rationale:
- Two rib families resist X/Y racking and twisting.
- Ribs complement longitudinal structural dividers.
- No continuous floor skin is retained.
- The pattern avoids isolated rectangular grid strips.

Static field estimate:
- Field: 164.325 × 216.25 mm.
- Field area: 35535.28125 mm2.
- Open area estimate: 25316 mm2.
- Open percentage: 71.2419%.

The open area is a 1 mm grid estimate with both rib bands represented. It is not Fusion
volume or slicer verification.

## 7. Fillet cross-section
Dividers:
- Vertical thickness: 2.5 mm.
- Base starts at z=7.5 mm.
- Vertical section rises 20 mm to z=27.5 mm.
- 5 mm quarter-radius fillets transition from both vertical sides to z=7.5 mm.

Exterior walls:
- 3 mm nominal wall.
- Interior-facing 5 mm quarter-radius fillets transition the wall bases into the lattice.
- Exterior wall geometry is outside the clear bottle envelope.

The fillets are solid quarter-radius extrusions along the X direction, continuous across each
half. Their curvature is intended to join both adjacent lattice planes structurally.

## 8. Bottle interference analysis
Lane clear width is 52.1875 mm.
- Round 41.275 mm bottle: 5.45625 mm lateral margin.
- Square 41.275 mm envelope: 5.45625 mm lateral margin.
- Octagonal envelope: no wider than an inscribed 41.275 mm bounding width in the static estimate.
- 133.35 mm bottle: unrestricted longitudinally within 334.65 mm lane clearance.

No radius reduction or wall movement is performed. Fillet intrusion into a lane is reported
through the 52.1875 mm nominal clear-width calculation only; exact Fusion profile clearance
requires execution.

## 9. Inventory capacity
Measured inventory:
- 41 containers.
- Total measured bottle length: 3879.85 mm.
- Three layers provide 12 continuous lane surfaces.
- Total unrestricted lane length across three layers:
  `3×4×334.65 = 4015.8 mm`.
- Sum of bottle lengths is 3879.85 mm.

Therefore, the 41 bottles fit by total longitudinal length at a single-bottle-end-to-end
assumption, with 135.95 mm aggregate remaining clearance before transverse and insertion
spacing. This is a length-only capacity estimate, not a measured packing solution.

No fixed compartment boundaries are present, so mixed bottle lengths may share lanes.

## 10. Seam and torsional load paths
The mating seam is X=170.325 mm.
- No transverse divider crosses the seam.
- The three 2.5 mm longitudinal dividers align across identical halves.
- Diamond ribs intersect the seam area on each half.
- Existing dovetails remain as temporary alignment/shear features.
- Longitudinal dividers provide bending load paths.
- Diamond ribs provide in-plane diagonal load paths.
- Local solid rib intersections at the seam are favored over isolated rib ends.

## 11. Stacking and visualization
- `PART='half'` generates one half.
- `PART='assembled'` generates one assembled layer.
- `PART='stacked'` adds two additional layer instances at z=51.0417 and 102.0834 mm.
- Ghost models include the 133.35 mm longest bottle and mixed lengths.
- Representative square bottle envelopes remain available.
- Stacking engagement is not modeled.

## 12. Mating and printing concerns
- The 45-degree ribs create 45-degree overhang faces on the underside.
- All ribs begin at z=0, preserving a flat printing surface.
- Rib intersection density may require support in slicer preview despite 45-degree nominal angle.
- Diamond rib profiles near rounded exterior corners require Fusion profile review.
- Concave fillet profiles have not been Fusion-verified.
- The 7.5 mm rib depth is 2.5 mm deeper than V13.2.

## 13. Material volume
Fusion volume and V13.2 comparison unavailable.

Static material indicators:
- V13.2 rib depth: 5 mm.
- V13.3 rib depth: 7.5 mm.
- V13.3 rib family replaces rectangular ribs.
- Volume comparison requires Fusion feature execution.

## 14. Outstanding decisions
1. Confirm that 52.1875 mm clear lane width is sufficient for actual bottle envelopes.
2. Confirm 20 mm divider height and 5 mm fillet clearance.
3. Confirm 7.5 mm rib depth is rigid enough at 0.4 mm nozzle.
4. Approve or revise the 51.0417 mm layer pitch.
5. Approve temporary dovetail reinforcement needs.
6. Decide whether 45-degree rib intersections require local solid nodes at the seam.

## 15. Validation
Static validation completed:
- Python compileall passed.
- Lane width: 52.1875 mm.
- Lane length: 334.65 mm.
- Vertical bottle clearance: 43.5417 mm.
- 41.275 mm bottle margin: 5.45625 mm.
- Diamond pitch: 19.5 mm perpendicular.
- Open area estimate: 71.2419%.
- Inventory total length: 3879.85 mm.

Not performed:
- Fusion runtime execution.
- Fusion sketch/profile verification.
- Fusion volume calculation.
- Slicer support preview.
- Physical printing or fit testing.
