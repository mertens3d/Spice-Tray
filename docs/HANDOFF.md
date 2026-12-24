# SpiceTray V13 Coordination Handoff

## 1. Current version and implementation status
V13 initial geometry implementation. The default generated model is one half of one tray layer
(`PART='half'`). This cycle implements only requirements that are directly derivable:
assembled dimensions, 3 mm nominal walls, 15 mm exterior vertical corner radius, floor lattice,
end-wall ridge, divider gussets, and bottle-layout settings.

No Fusion runtime validation has been performed. Mechanical connection and stacking geometry
remain unresolved.

## 2. Source files and responsibilities
- `SpiceTray.py`: preserved Fusion entry point and private module loader.
- `SpiceTray.manifest`: preserved Fusion script manifest.
- `settings.py`: central millimeter configuration and V13 derived dimensions.
- `geometry.py`: Fusion sketch, construction-plane, and extrusion boundary helpers.
- `tray.py`: legacy standalone tray body.
- `layer.py`: one-half/layer assembly, walls, rails, dividers, seam dovetails, ridges, and gussets.
- `lattice.py`: wall openings and V13 floor lattice.
- `stacking.py`: legacy stacking geometry, disabled (`ENABLE_STACKING=False`).
- `handles.py`: legacy handle geometry, disabled.
- `AGENTS.md`: persistent agent workflow and conventions.
- `docs/DESIGN_STATE.md`: authoritative mechanical state.
- `docs/CHANGELOG.md`: chronological implementation record.

## 3. Changed parameters
| Parameter | V12/baseline | V13 | Unit | Status |
|---|---:|---:|---|---|
| `ASSEMBLED_LENGTH` | 347.00 (from 113+113+121) | 340.65 | mm | calculated/approved formula |
| `ASSEMBLED_WIDTH` | 209.55 | 222.25 | mm | calculated/approved formula |
| `SECTION_LENGTHS` | (113,113,121) | (115,110.65,115) | mm | proposed allocation |
| `OUTER_ROW_CLEAR_LENGTH` | n/a | 115.00 | mm | approved target |
| `MIDDLE_ROW_CLEAR_LENGTH` | n/a | 110.65 | mm | derived |
| `HALF_LENGTH` | 173.50 | 170.325 | mm | derived |
| `LAYER_WALL` | 11.00 | 3.00 | mm | proposed approximate target |
| `HALF_END_WALL` | 1.50 | 3.00 | mm | proposed |
| `CORNER_RADIUS` | 2.00 | 15.00 | mm | approved initial radius |
| `FLOOR` | 2.00 | 2.00 | mm | unchanged |
| `RIB_WIDTH` | n/a | 3.00 | mm | approved initial value |
| `RIB_DEPTH` | n/a | 5.00 | mm | approved initial value |
| `FLOOR_CLEAR_OPENING` | n/a | 16.50 | mm | proposed initial value |
| `MOCK_LENGTHS` | (107.95,107.95,114.3) | (107.95,112.52,107.95) | mm | measured tallest middle bottle |
| `ENABLE_STACKING` | false | false | boolean | unchanged |

The middle mock length is 112.52 mm based on the measured tallest bottle. The derived
110.65 mm middle section is shorter, producing a 1.87 mm conflict.

## 4. Complete current parameter table
| Parameter | Value | Unit |
|---|---:|---|
| `ASSEMBLED_LENGTH` | 340.65 | mm |
| `ASSEMBLED_WIDTH` | 222.25 | mm |
| `HALF_LENGTH` | 170.325 | mm |
| `DEPTH` | 46.0 | mm |
| `FLOOR` | 2.0 | mm |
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
| `MOCK_LENGTHS` | (107.95,112.52,107.95) | mm |
| `BOTTLE_OPACITY` | 0.30 | fraction |
| `TOTE_LENGTH` | 349.25 | mm |
| `TOTE_WIDTH` | 215.90 | mm, visual assumption |
| `TOTE_HEIGHT` | 155.0 | mm, assumed |

## 5. Overall and half-tray dimensions
- Assembled length: 340.65 mm.
- Assembled width: 222.25 mm.
- One half length: 170.325 mm.
- One half width: 222.25 mm.
- Model height: 48.0 mm (`2 + 46`).
- Two identical halves rotate 180 degrees around Z to assemble.

## 6. Bottle compartment clear dimensions
The implementation divides each half width into four transverse bays. The nominal bay pitch
is approximately:

`(222.25 - 2*3 - 4 - 2*2) / 4 = 52.0625 mm`

Because exact divider clearances are not modeled, report 52.06 mm nominal bay pitch, not a
claim of measured bottle clearance.

- Outer longitudinal sections: 115.0 mm clear target.
- Middle longitudinal section: 110.65 mm clear target.
- Nominal middle allocation is 1.87 mm shorter than the tallest 112.52 mm measured bottle.
- Twelve mock bottles remain: four bays in each of three longitudinal sections.

## 7. Floor, wall, rail, divider, and gusset dimensions
- Side wall: 3.0 mm.
- End wall: 3.0 mm.
- Upper rail: 12.0 mm nominal height.
- Lower rail: 7.0 mm nominal height.
- 1.0 mm rail extra is retained for current wall geometry.
- Floor base: 2.0 mm.
- Floor rib width: 3.0 mm.
- Floor rib depth: 5.0 mm above the floor.
- Floor clear opening: 16.5 mm nominal.
- Internal divider height: 12.0 mm above floor.
- End-wall ridge: 5.0 mm inward depth by 6.0 mm height.
- Proposed divider gussets: 12.0 mm longitudinal depth by 7.0 mm height.

## 8. Vertical space budget
Actual V12 model height is calculated as 48.0 mm. The measured remaining clearance above the
V12 prototype is 4 3/8 in = 111.125 mm.

Three layer bodies require:

`3 * 48 = 144 mm`

For the assumed 155 mm tote internal height:

`155 - 144 = 11 mm`

is left for stacking engagement, gaps, lid clearance, and straps before considering bottle
height/overlap. The 111.125 mm clearance above one V12 prototype does not by itself establish
the capacity of two additional layers. Stacking remains disabled.

## 9. Mechanical connection details
Existing dovetails remain enabled in `seam_joint()` and are unchanged from V12. No pin,
screw, captive nut, or boss geometry has been added.

Candidate scheme for ChatGPT review:
- Replace or supplement dovetails with 3-4 mm reversible alignment pins.
- Use one recessed countersunk machine screw per half at a seam-side reinforced boss.
- Use captive threaded insert/nut inside a local solid boss.
- Assembly direction: top-down for pins, normal to the seam/upper rail for screws.
- Keep all hardware accessible after the halves are seated.
- Add no embedded heat-set or bonded fastener.

## 10. Model volume
Fusion volume could not be obtained because Fusion runtime and a runnable local Python
interpreter/API environment are unavailable in this cycle.

## 11. Geometry conflicts and dimensional constraints
- The middle 110.65 mm section conflicts with the 112.52 mm measured bottle length by 1.87 mm.
- The modeled tote width is 215.90 mm but the tray width is 222.25 mm. Physical tote
  width/interference is unresolved.
- The exact assembled length was met by reducing the middle section, not by changing walls.
- Corner radius of 15 mm is initial and may conflict with the 3 mm wall if a Fusion profile
  becomes invalid near cavity transitions.
- The floor lattice is preliminary; Fusion feature resolution and slicer bridging are not validated.

## 12. Assumptions and deviations
- The 347 mm V12 assembled length is derived from `(113 + 113 + 121)`.
- The middle 110.65 mm value is a derived allocation, not an approved mechanical value.
- The 16.5 mm floor opening is within the approved 15-20 mm range.
- The 5 mm rib depth is upward from the 2 mm floor base.
- The 155 mm tote height and 215.90 mm tote width remain visual assumptions.
- No stacking geometry was finalized.
- No hardware sizes or bosses were finalized.

## 13. Files modified
- `settings.py`
- `layer.py`
- `lattice.py`
- `AGENTS.md`
- `docs/DESIGN_STATE.md`
- `docs/HANDOFF.md`
- `docs/CHANGELOG.md`
- `.gitignore`

## 14. Validation performed
- V12 baseline committed as Git root commit `dbb8936`.
- Static Python compilation passed using the cached runtime:
  `C:\Users\info\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe -m compileall -q`
- Git diff reviewed.
- No Fusion execution, volume calculation, slicer validation, or physical fit testing performed.

## 15. Outstanding ChatGPT decisions
1. Approve or revise the 110.65 mm middle section so it accommodates the 112.52 mm measured bottle.
2. Confirm whether the 115 mm target is clear length or exterior section length.
3. Approve 3 mm nominal walls and 15 mm exterior corner radius.
4. Approve or revise the 16.5 mm floor opening and 5 mm rib depth.
5. Approve the physical tote width or provide a measured internal width.
6. Decide whether 3 mm walls, ridge, gussets, and floor ribs provide sufficient rigidity.
7. Select a reversible seam connection and approve pin/screw/nut hardware sizes and location.
8. Provide stacking gap, bottle overlap, lid clearance, and strap constraints.

## 16. Recommended physical measurements and prototype tests
- Measure actual tote internal length, width, height, lid clearance, and lifting strap path.
- Measure the longest bottle in both longitudinal and transverse orientation.
- Print a small half-wall/floor lattice coupon for deflection and bridging.
- Print one half and verify the 180-degree mate, dovetail clearance, wall slots, and ridge.
- Measure bay clear width at the floor and at divider height.
- Measure layer weight and print time against the 13.75-hour V12 half baseline.
