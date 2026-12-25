# SpiceTray Python code map

Start here if you are reading the code rather than changing Fusion manually.
The main script and existing selective rebuild dialog have not moved.

| File | Responsibility |
|---|---|
| `src/config.py` | Active dimensions, print tolerances, feature switches |
| `src/assembly/builders.py` | Dispatch names to the independent group builders |
| `src/assembly/parts.py` | Assemble masters, mirrors and repeated instances |
| `src/assembly/components/floor.py` | Floor, foundations, finger slots |
| `src/assembly/components/corners.py` | Corner column and cove |
| `src/assembly/components/side_wall.py` | Long panels, strap reinforcement |
| `src/assembly/components/end_wall.py` | End panel, through-mortises, seats |
| `src/assembly/components/swim_lane.py` | Divider panels and through-tenons |
| `src/assembly/components/butterflies.py` | Key, mortise, pad geometry |
| `src/assembly/components/reveals.py` | Shared seam and exposed corner bevels |
| `src/assembly/components/stacking_seats.py` | End-wall landing loft |
| `src/assembly/components/references.py` | Ghost bottles and tote |
| `src/assembly/components/panel_geometry.py` | Common panel sketch, fingers and holes |
| `src/assembly/components/common.py` | Fusion occurrences and sketch utilities |
| `src/geometry/wall_profiles.py` | Pure mathematical wall silhouettes |
| `src/geometry/wall_voronoi.py` | Deterministic constrained wall openings |
| `src/geometry/end_tenons.py` | Shared fit dimensions and mortise geometry |
| `src/geometry/floor_voronoi.py` | Pure mathematical floor openings |
| `src/assembly/modular.py` | Deliberate compatibility boundary for older callers |
| `src/assembly/reuse.py` | True mirrored solids and repeated components |

### Conventions

- Python modules use snake_case; PascalCase for classes, UPPER_CASE for
  constants. A leading underscore marks an internal helper.
- Group builder = assembly/placement; component builder = Fusion features;
  geometry module = math without Fusion. Do not put CAD API calls into
  pure math modules. All design dimensions use mm; Model converts to cm
  only at the Fusion API boundary.
- Keep imports explicit, functions focused, and comments on the non-obvious
  mechanical intent. Use small parameter objects when they improve readability;
  do not require classes for stateless geometry calculations.
- Prefer the shared formula for both halves of a joint; never independently
  hard-code an insert and receiver. Write tests for fit and shape constraints.
- Do not rebuild each repeated solid. Use a master and occurrences; create a
  physical mirrored variant only when handed geometry genuinely differs.
- `modular.py` retains compatibility imports so the entry point and existing
  orchestration need not be rewritten in the same change; put new feature
  implementations into component modules instead.
- Test without Fusion: `python -m unittest discover -s tests`.
  Use Fusion for real BRep/assembly checks, and slicer/coupons for print fit.
