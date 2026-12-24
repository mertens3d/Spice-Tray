# SpiceTray V13.2 Coordination Handoff

## 1. Current implementation status
V13.2 staggered compartment geometry is implemented in the active project.

- Baseline preserved: Git tag `V13.1`, commit `62d8ca4`.
- Active dimension set: 340.65 mm length, 222.25 mm width.
- Exterior corner radius: 15 mm.
- Nominal exterior wall: 3 mm.
- Default output: one printable half.
- Four longitudinal lanes.
- Each lane has 330 mm of clear compartment length.
- Existing dovetails remain.
- No replacement hardware or stacking geometry added.
- No Fusion runtime or physical-print validation claimed.

## 2. Source files
- `SpiceTray.py`: preserved Fusion entry point.
- `src/config.py`: V13.2 dimensions and inventory data.
- `src/model.py`: Fusion API boundary helpers.
- `src/assembly/layer.py`: staggered lane layout, rails, dividers and assembled visualization.
- `src/geometry/lattice.py`: open floor lattice and open-area calculation.
- `src/utils/inventory.py`: inventory and clearance sensitivity report.
- `AGENTS.md`: persistent agent instructions.
- `docs/DESIGN_STATE.md`: mechanical state.
- `docs/CHANGELOG.md`: change record.
- `docs/versions/V13.1.md`: preserved V13.1 report.

## 3. Complete mechanical parameter table
| Parameter | Value | Unit |
|---|---:|---|
| Assembled length | 340.65 | mm |
| Assembled width | 222.25 | mm |
| Half length | 170.325 | mm |
| Exterior corner radius | 15.0 | mm |
| Nominal exterior side wall | 3.0 | mm |
| Total exterior end-wall thickness | 6.0 | mm |
| Body depth | 46.0 | mm |
| Floor base | 0.0, removed | mm |
| Floor rib width | 3.0 | mm |
| Floor rib depth | 5.0 | mm |
| Floor clear opening | 16.5 | mm |
| Upper perimeter rail | 12.0 | mm |
| Lower perimeter rail | 7.0 | mm |
| Divider height above lattice | 12.0 | mm |
| Lane count | 4 | lanes |
| Lane clear length | 330.0 | mm |
| Lane clear width | 53.3125 | mm |
| Longitudinal lane divider thickness | 1.0 | mm each |
| Total lane-divider thickness | 3.0 | mm |
| Transverse divider thickness | 1.5 | mm |
| Dimensional allowance | 1.65 | mm |
| Divided allowance per exterior | 0.825 | mm |
| Staggered lane pattern | 120/90/120 | mm |
| Middle lane pattern | 110/110/110 | mm |
| Mock bottle diameter | 41.275 | mm |

## 4. Top-view lane layout
```text
                         Mating seam
                              |
3.825  123.825 125.325 215.325 216.825 336.825
  |       |        |        |        |       |
| 120 mm  | 90 mm |  120 mm  |
| 110 mm  |   110 mm    |110|
| 110 mm  |   110 mm    |110|
| 120 mm  | 90 mm |  120 mm  |
```

Exact assembled boundaries:
- Exterior clear start: 3.825 mm.
- Top/bottom first transverse boundary: 123.825-125.325 mm.
- Top/bottom second transverse boundary: 215.325-216.825 mm.
- Middle-lane first boundary: 113.825-115.325 mm.
- Middle-lane second boundary: 225.325-226.825 mm.
- Exterior clear end: 336.825 mm.

The 0.825 mm allowances at each end are outside the 330 mm lane clear length. The three
compartment segment lengths remain exactly 120/90/120 or 110/110/110 mm.

## 5. Actual compartment dimensions
Transverse clear width:

`(222.25 - 6.0 - 3.0) / 4 = 53.3125 mm`

Thus each lane has 53.3125 mm clear width.

Longitudinal clear segments:
- Staggered outer lanes: 120.0 mm, 90.0 mm, 120.0 mm.
- Two middle lanes: 110.0 mm, 110.0 mm, 110.0 mm.
- Every lane sums to 330.0 mm clear length.

Nominal lateral margin for a 41.275 mm bottle:

`(53.3125 - 41.275) / 2 = 6.01875 mm`

## 6. Inventory
Measured inventory in mm:

| Length | Quantity |
|---:|---:|
| 53.975 | 7 |
| 57.150 | 5 |
| 82.550 | 1 |
| 101.600 | 3 |
| 104.775 | 7 |
| 107.950 | 4 |
| 114.300 | 6 |
| 117.475 | 5 |
| 127.000 | 1 |
| 130.175 | 1 |
| 133.350 | 1 |

Total: 41 containers. Target: 38 containers shorter than 127 mm.

### Compartment capacity
Across three identical layers:
- 120 mm compartments: 12.
- 110 mm compartments: 18.
- 90 mm compartments: 6.
- Total compartment cells: 36.

Two 120 mm cells are needed for paired short bottles. One 110 mm cell is also suitable for
a pair of 53.975 mm bottles at 1-2 mm insertion clearance.

### Exact aggregate allocation
For 1 mm insertion clearance:
- 120 mm:
  - 114.300 mm × 6
  - 117.475 mm × 5
  - 53.975 + 57.150 mm pair × 1
- 110 mm:
  - 101.600 mm × 3
  - 104.775 mm × 7
  - 107.950 mm × 4
  - 53.975 + 53.975 mm pair × 1
  - 57.150 mm × 1
  - 53.975 mm × 1
  - 57.150 mm × 1 additional in the three 110 mm spare cells
- 90 mm:
  - 82.550 mm × 1
  - 53.975 mm × 3
  - 57.150 mm × 2

This allocation fills all 36 compartment cells after the two pairs are included.

### Per-layer distribution
Layer 1:
- 120: 114.300×2, 117.475×2.
- 110: 101.600, 104.775×2, 107.950, pair(53.975×2), 57.150.
- 90: 82.550, 53.975.

Layer 2:
- 120: 114.300×2, 117.475×2.
- 110: 101.600, 104.775×2, 107.950, 57.150, 53.975.
- 90: 57.150, 53.975.

Layer 3:
- 120: 114.300×2, 117.475, pair(53.975+57.150).
- 110: 101.600, 104.775×3, 107.950×2.
- 90: 57.150, 53.975.

The 110 mm pair compartment has clearance `110 - (53.975+53.975+insertion)`.
- 1 mm insertion: 2.05 mm.
- 2 mm insertion: 1.05 mm.
- 3 mm insertion: -0.95 mm, so it does not fit.

The 120 mm pair compartment has clearance:
- 53.975+57.150=111.125 mm.
- 1 mm insertion: 7.875 mm.
- 2 mm insertion: 6.875 mm.
- 3 mm insertion: 5.875 mm.

### Sensitivity
| Insertion clearance | 38 shorter-than-5-inch bottles |
|---|---|
| 1 mm | Accommodated |
| 2 mm | Accommodated |
| 3 mm | Not accommodated in the stated layout |

Unaccommodated at all clearances:
- 127.000 mm × 1
- 130.175 mm × 1
- 133.350 mm × 1

Remaining spare target compartments: 0.

At 3 mm insertion, the layout cannot accommodate the 38 target bottles without moving
bottle classes or changing compartment geometry. The 114.300 mm and 117.475 mm bottles
require all 12 of the 120 mm cells, leaving no practical 120 mm cell for a two-short-bottle
pair.

## 7. Reinforcement
The V13.1 full-width inward ridge and gusset blocks are removed.

- Continuous 3 mm exterior end walls remain.
- Continuous upper/lower perimeter rails remain.
- Lane dividers are 1 mm walls repeated across three positions.
- Transverse divider walls are 1.5 mm thick inside individual staggered lanes.
- Local 3 mm deep gussets may be placed in transverse-divider planes.
- Gussets are 7 mm high and remain in divider material, not bottle clear volume.
- Rounded exterior corners are outside the four lane centers and 41.275 mm bottle envelopes.
- Square, round and octagonal bottle envelopes retain at least 6.01875 mm lateral lane margin.

## 8. Seam interference
The mating seam is X=170.325 mm.

- The top/bottom 90 mm compartments span X=125.325-215.325 mm and are not cut at the seam.
- The two middle 110 mm compartments span 115.325-225.325 mm and are not cut at the seam.
- No 1.5 mm transverse divider is placed at X=170.325 mm.
- Each half receives only one staggered transverse divider in each lane.
- Rotating the second half 180 degrees places its divider at the second assembled boundary.
- The identical halves remain interchangeable and the seam adds no central partition.

## 9. Floor and wall lattice
- Continuous 2 mm floor removed.
- 3 mm wide ribs at z=0-5 mm.
- Approximately 16.5 mm through-hole openings.
- Flat z=0 printing surface.
- Perimeter ribs and rails connect the lattice.
- Enlarged wall openings remain.

For the half-field:
- X span: 164.325 mm.
- Y span: 216.250 mm.
- Field area: 35535.28125 mm2.
- Openings: approximately 8 by 10.
- Open area: 21780 mm2.
- Open-area percentage: 61.2912%.

## 10. Connections and stacking
- Existing dovetails remain temporarily.
- Localized dovetail reinforcement may remain within the sidewall envelope.
- Replacement pins, plates or captive hardware are not implemented.
- Stacking geometry remains disabled.
- The 24×6 mm lifting strap slots remain in the side rails.

## 11. Visualization
The assembled model remains optional:
- 112.52 mm long ghost bottle class.
- 107.95 mm medium ghost bottle class.
- 82.55 mm short ghost bottle class.
- 53.975/57.150 mm paired ghost bottle class.
- Bottle visibility remains toggled by `SHOW_BOTTLES`.
- 180-degree assembled visualization remains available under `PART='assembled'`.

## 12. Outstanding mechanical decisions
1. Approve 1-2 mm insertion clearance as the practical target.
2. Decide whether 127 mm and longer containers are outside the scope or require a separate compartment.
3. Approve or revise the 90 mm staggered compartment size.
4. Approve lane-divider and gusset print/reinforcement thickness.
5. Confirm the tote width and strap path.
6. Approve the dovetail reinforcement approach.
7. Do not finalize stacking geometry until lid and strap clearance are measured.

## 13. Validation
Static validation completed:
- Python compileall passed.
- Lane clear width: 53.3125 mm.
- Lane clear lengths sum to 330 mm.
- Exterior length: 340.65 mm.
- Seam position inside the 90 and 110 mm middle segments.
- Target inventory: 38 containers.
- 1 mm and 2 mm clearance pass.
- 3 mm clearance fails for the layout.
- Floor open-area percentage: 61.2912%.

No Fusion runtime, volume, slicer or physical-fit validation was performed.
