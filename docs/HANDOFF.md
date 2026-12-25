# SpiceTray V14.2 — selective rebuild handoff

## Status

V13.6 is preserved in commit `4097024`, and the preceding V14.0 work is preserved in
`dc3f4f5`. V14.2 is a partially validated implementation candidate, not print-ready. The user
selected separately printed corner columns rather than columns fused to the floor.

## Implementation

The script operates on the active design and presents group selection, select/deselect-all,
optional direct dependencies and an unimplemented interface-validation option. The user
manages component visibility manually in Fusion. The nine fixed groups, ownership markers and subgroup names are in
`src/assembly/names.py`; builders are in `src/assembly/builders.py`, replacement logic in
`src/assembly/rebuild.py`, and the command dialog in `src/utils/rebuild_dialog.py`.
The floor is no longer fused to the separately generated column bodies. Side and divider
center segments are grouped under `Center Bridging Panels`; bottles and tote have their own
top-level groups. Decorative wall cuts are disabled, while strap cuts and the floor lattice
remain. Progress uses Fusion's documented opaque native dialog and recenters after groups.

Only SpiceTray-owned matching groups with a single occurrence can be replaced. The replacement
is destructive: the existing group is deleted before construction, so a failed build may
leave it absent. Root-level affected regular/as-built joints are removed and reported, but
not recreated. Nested joints, rigid groups, external references and timeline effects have
not been handled or verified; do not test in a valuable design. Interface validation and
joining hardware are not implemented. Column bodies are still housed together rather than
being independently exportable components.

Sidewalls and dividers share true-arc swoops and flat low center bridges, with full-height
strap regions; the user reports the longitudinal walls look good in Fusion. Corner columns
now have curved interior cutbacks and keyed feet, seam posts are removed, and endwall grooves
are backed and extend to the bottom. Rebuild `Floor`, `Corner Columns`, and `End Walls`
together to inspect the new interfaces. These changes have not been run in Fusion. Check
especially for interference with the R5 foundations, receiver mating and tenon seating.
Stacking supports and fully verified flush undersides remain outstanding. Stacked generation
is not wired into the new entry point.

## Validation

- Four focused pure-Python selection/replacement tests pass using Fusion's bundled Python.
- `compileall` succeeds. Pylance syntax checks passed for the new orchestration modules.
- Baseline full suite: 21 tests, two pre-existing errors in legacy wall-pattern validation
  because V14 dimensions violate its protected field; the other 19 passed.
- A first all-groups build in the manually cleared active design reported completion in
  Fusion. The user reports selective and repeated rebuilds appear to work. The hardware
  group is empty. Detailed visibility, joint, collision, slicer and physical tests remain.
- The attempted automatic dialog reopening failed in Fusion and was removed. Restart the
  script manually for each rebuild.
- Eighteen focused geometry, mocked sketch, divider and selective-rebuild tests pass. These
  do not prove Fusion sketch creation, mating or physical function.
- Nominal base half exceeds a 220 mm printer bed by 2.25 mm; the tray exceeds the assumed
  tote width by 6.35 mm. Measure actual equipment and tote before design approval.

Next: inspect the rebuilt corners, floor, endwall interfaces and Fusion timeline effects.
Do not claim successful
assembly, printability or physical fit on the basis of mocked tests.
