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

## Derived V13 dimensions
- V12 assembled length: 347 mm.
- V13 assembled length: 340.65 mm (`347 - 6.35`).
- V12 assembled width: 209.55 mm.
- V13 assembled width: 222.25 mm (`209.55 + 12.70`).
- Each half length: 170.325 mm (`340.65 / 2`).
- Prescribed section lengths: outer 115 mm, middle 110.65 mm, outer 115 mm.
- Nominal wall thickness: 3 mm.
- End-wall thickness: 3 mm.
- Floor thickness: 2 mm.
- Overall model height: 48 mm (`FLOOR + DEPTH`).
- Divider height above floor: 12 mm.
- V12 model height: 48 mm (calculated).

## Bottle layout
The layer is divided into three longitudinal sections and four transverse bays. Nominal clear
bay width is approximately 52.06 mm. Nominal clear middle section length is 110.65 mm, which
is 1.87 mm shorter than the tallest measured 112.52 mm bottle. This is a significant middle-row
usability conflict and requires ChatGPT approval or a revised length allocation.

## Wall and floor
- Continuous upper/lower side rails remain.
- Diamond wall openings use the existing lattice module.
- Nominal side and end walls are 3 mm.
- The floor base remains 2 mm thick.
- 3 mm by 5 mm ribs are placed on the floor, with 16.5 mm clear openings.
- An inward 5 mm deep by 6 mm high end-wall ridge is proposed.
- Local 12 mm deep by 7 mm high gusset-like blocks reinforce divider intersections.

## Mechanical connection
The existing male/female dovetails remain. A replacement pin/screw/captive-nut scheme is not
implemented pending hardware size, location, and assembly-direction approval.

## Stacking and vertical space
- V12 measured prototype top clearance: 4 3/8 in = 111.125 mm.
- V12 calculated model height: 48 mm.
- Assumed tote internal height: 155 mm, not measured.
- A maximum of 3 x 48 mm = 144 mm is consumed by layer bodies, before gap, lid, straps,
  stacking engagement, and bottle overlap. This leaves no stacking geometry finalized.

## Known geometry conflicts
- The modeled tote width is 215.90 mm while the V13 tray is 222.25 mm wide; no physical tote
  width measurement is present.
- The middle section is shorter than the tallest measured bottle.
- No Fusion runtime or slicer validation has been performed.
