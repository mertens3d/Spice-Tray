# SpiceTray V13 Design State

## Status
- Baseline: V12 committed as Git root `dbb8936`.
- Implementation: V13 initial geometry in progress; no Fusion runtime validation claimed.
- Default: `PART='half'`, yielding one printable half of one tray layer.

## Approved unambiguous requirements
| Parameter | Status | Value |
|---|---|---:|
| Assembled length reduction | Approved | 6.35 mm |
| Assembled short dimension increase | Approved | 12.70 mm |
| Exterior vertical corner radius | Approved initial value | 15 mm |
| Tallest measured bottle | Measured | 112.52 mm |
| Target outer-row clear length | Approved | 115 mm |
| Nominal sidewall target | Approved | approximately 3 mm |
| Floor rib width | Approved initial value | 3 mm |
| Floor rib depth | Approved initial value | 5 mm |
| Floor clear opening | Approved initial range | 15-20 mm |
| Initial floor clear opening | Proposed | 16.5 mm |
| Printer nozzle | Measured/specification | 0.4 mm |

## Derived V13.1 dimensions
- V12 assembled length: 347 mm.
- V13 assembled length: 340.65 mm (`347 - 6.35`).
- V12 assembled width: 209.55 mm.
- V13 assembled width: 222.25 mm (`209.55 + 12.70`).
- Each half length: 170.325 mm (`340.65 / 2`).
- Actual outer-row clear length: 115 mm.
- Outer longitudinal section allowance: 135 mm, including 3 mm end wall, 5 mm end ridge,
  115 mm clear bottle space, and 12 mm divider gusset depth.
- Maximum middle-row clear length: 70.65 mm, from
  `340.65 - 2*135`.
- Per-bay transverse clear width: 52.0625 mm.
- Nominal wall thickness: 3 mm.
- End-wall thickness: 3 mm.
- Continuous floor skin: removed.
- Overall model height: 48 mm (`FLOOR + DEPTH`).
- Divider height above floor: 12 mm.
- V12 model height: 48 mm (calculated).

## Bottle layout
The layer is divided into three longitudinal sections and four transverse bays. The actual
per-bay clear width is 52.0625 mm. The outer rows use 112.52 mm mock bottles. The middle row
is intentionally shorter; the maximum unobstructed mock length is 70.65 mm. This includes
the end-wall/ridge and divider-gusset allowances.

## Wall and floor
- Continuous upper/lower side rails remain.
- Diamond wall openings use the existing lattice module.
- Nominal side and end walls are 3 mm.
- No continuous 2 mm floor skin remains.
- 3 mm wide by 5 mm deep ribs rise from the z=0 printing surface.
- 16.5 mm square clear openings are repeated over the open lattice field.
- Calculated lattice open area is 61.2912 percent in the 35535.28125 mm2 half-footprint field.
- An inward 5 mm deep by 6 mm high end-wall ridge is proposed.
- Local 12 mm deep by 7 mm high gusset-like blocks reinforce divider intersections.

## Mechanical connection
The existing male/female dovetails remain. A replacement pin/screw/captive-nut scheme is not
implemented pending hardware size, location, and assembly-direction approval.

## Stacking and vertical space
- V12 measured prototype top clearance: 4 3/8 in = 111.125 mm.
- V12 calculated model height: 48 mm.
- Total available height to usable upper boundary: 159.125 mm.
- Three V13.1 layer bodies require 144 mm if each remains 48 mm tall.
- Calculated residual: 15.125 mm for lid clearance, stacking engagement, gaps, and straps.
- No stacking geometry is finalized.

## Known geometry conflicts
- The modeled tote width is 215.90 mm while the V13 tray is 222.25 mm wide; no physical tote
  width measurement is present.
- The middle section is shorter than the tallest measured bottle.
- No Fusion runtime or slicer validation has been performed.
