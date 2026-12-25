# SpiceTray Changelog

## V16 Stage 7 — organic flat-panel candidate
- New inboard stacking crests, lower corners and lower center crest.
- Replaced projecting end receivers with paired through-tenons and mortises.
- Added constrained rounded wall Voronoi openings and final-surface seam bevels.
- Reworked pad handedness for flat printing; updated floor slots and key placements.
- Split component builders and shared geometry; preserved mirrored/reuse pipeline.
- 73/75 tests pass; prior two inactive legacy failures remain. Fusion review pending.

## V16 Stage 6 — Voronoi floor candidate
- Added a default optional Voronoi floor with 60 R1 rounded cells per half,
  symmetric staggered site fields, minimum 3 mm ribs and protected foundation,
  corner and seam bands. Retained the diamond lattice selection.
- Shared one deferred-compute sketch/cut/join workflow for either pattern; all
  floor thickness, joints, assembly grouping and wall geometry remain unchanged.
- 68 of 70 tests passed, including 14 new floor tests; two disabled legacy wall
  perforation tests already fail in the baseline. Fusion and physical validation pending.

## V16 Stage 5.1 — component reuse candidate
- Retained Stage 3–5 profiles, dimensions, lofts and joint reveals.
- Reused one master for floor halves, endwalls, each bridge family and each key type.
- Derived true reflected corner, outer sidewall and divider-end variants from masters.
- Preserved group-local ownership, visibility and selective rebuild.
- Added per-layer quantities, one final solid per reflected part, volume/bounds checks,
  and mocked reuse/placement tests. Opposite-side rounding now mirrors the master.
- Fusion runtime and physical testing remain pending; Stage 6 floor unchanged.

## V16 Stage 2 — endwall review candidate
- Preserved Stage 1 at `b009c6c` and archived its design state.
- Added a tangent-arc endwall swoop, 2 mm receiver-root blends, selected R0.8 top-edge
  fillets and configurable guarded 0.6 mm exterior dish lofts. Bed-facing and
  receiver-adjacent top-edge rounds remain deferred to protect functional backing.
- The End Walls-only Fusion rebuild completed; the user confirmed root activation.
  Images show visible oval dish outlines and surface seams, requiring aesthetic review.
  Divider heights remain mismatched until Stage 3.
- 31 focused tests, compilation and Pylance syntax checks pass. No support-free print
  orientation, interference clearance or physical fit has been demonstrated.

## V16 Stage 1 — corner sweep correction
- Preserved V15.1 at `c131541` and archived its design state.
- Reversed the quarter-revolution directions so the column cove sweeps into the intended
  corner instead of over an adjoining foundation. All existing dimensions are unchanged.
- The Corner Columns-only Fusion rebuild completed. One close-up was visually reviewed;
  the user considers the immediate defect fixed, with further refinement deferred.
- Added automatic root-component activation after rebuilds; 29 focused tests, compilation
  and Pylance syntax checks pass. Root activation itself has not yet run in Fusion.
- Sections, interference, printability and physical fit remain unverified; later V16 stages
  require explicit approval.

## V15.1 — unvalidated joint and cove candidate
- Preserved V15 as `d9d366a` and archived its design state.
- Reduced side pads to 4 mm total, added symmetric 3.5 mm divider pads and six divider
  keys, application-specific butterfly parameters, and wall-joint coupons.
- Added revolved column-owned corner coves and separate end-cove parameters. The current
  corner requires matching side and end profiles; unequal settings are explicitly rejected.
- Retained the diamond floor and recorded the Voronoi floor as a future experiment.
- 28 focused Python/mocked tests and compilation passed. V15.1 Fusion, mating, assembly,
  slicing and physical fit are pending.
- A Fusion all-groups run completed all builders except Joining Hardware, which failed
  on a wall coupon's pad-blend edges. Moved coupon-group hiding until after construction;
  the fix and the user's reported model-visibility issue require Fusion verification.

## V15 — unvalidated joint refinement candidate
- Preserved V14.2 at `b68a6ea` and archived its design state.
- Added shared rounded butterfly keys and mortises, centered seam-avoiding finger patterns,
  tip chamfers, foundation shoulders, receiver blends and revised strap/swoop integration.
- Added muted group appearances and separately selectable clearance coupons under Joining
  Hardware; coupons are hidden initially. Appearance failures are reported without deleting
  generated groups.
- The 15.2 mm foundation has the user-approved sharp shoulder/arc junction. Static warnings
  identify assumed square-bottle plan overlap and tote width excess with side pads.
- 24 focused Python/mocked tests and compilation passed. Full discovery had two
  pre-existing legacy wall-pattern errors. V15 clearance, printability, assembly and
  physical testing remain outstanding.
- A hardware-only Fusion build failed on a two-body finger coupon insert. Changed the
  rectangular inserts to cut from one solid blank; the fix awaits Fusion verification.

## V13 - 2026-12-23
- Initialized Git metadata in the active project and committed the V12 baseline.
- Established V13 settings for 340.65 mm length, 222.25 mm width, 3 mm walls, and 15 mm
  exterior corner radius.
- Added a 16.5 mm nominal clear-opening floor lattice with 3 mm ribs and 5 mm rib depth.
- Added proposed end-wall ridges and divider-aligned gussets.
- Retained the existing dovetails and stacking modules for later approval.
- Added agent and design documentation.
- Static Python compilation passed with the cached runtime.
- Fusion runtime, volume, slicer, and physical prototype validation remain pending.

## V13.1 - 2026-12-23
- Converted the implementation to supporting `src/` packages compatible with the Fusion loader.
- Changed outer-row clear allocation to 115 mm actual unobstructed length.
- Moved 112.52 mm mock bottles to the outer longitudinal sections.
- Calculated maximum middle-row bottle length as 70.65 mm.
- Calculated exact four-bay clear width as 52.0625 mm.
- Removed the continuous 2 mm floor skin; retained 3 mm x 5 mm ribs at z=0-5 mm.
- Calculated lattice open area as 61.2912 percent of the half lattice field.
- Limited 15 mm vertical corner rounding to exterior ends; seam remains square.
- Recalculated total vertical budget to 159.125 mm and three-layer residual to 15.125 mm.
- Documented horizontal dowel, underside plate, and reinforced-dovetail alternatives.
- Preserved existing dovetails; no final hardware geometry added.
- Python compile and static dimensional calculations passed.

## V13.2 - 2026-12-23
- Preserved V13.1 with Git tag `V13.1`.
- Implemented four staggered longitudinal bottle lanes.
- Set exact lane clear width to 53.3125 mm.
- Implemented 120/90/120 and 110/110/110 compartment patterns.
- Removed the V13.1 full-width end-wall ridge.
- Retained open floor lattice and continuous perimeter rails.
- Added middle-compartment clearance across the mating seam.
- Added static inventory support for 41 measured containers.
- Established target accommodation at 1-2 mm insertion clearance.
- Flagged 3 mm insertion clearance as infeasible without layout changes.

## V13.3 - 2026-12-23
- Preserved V13.2 with Git tag `V13.2`.
- Removed transverse and staggered compartment geometry.
- Implemented four continuous swim lanes.
- Set lane clear width to 52.1875 mm and assembled clear lane length to 334.65 mm.
- Added 2.5 mm longitudinal dividers at 20 mm height.
- Added 5 mm concave divider and exterior-wall base fillets.
- Increased lattice depth to 7.5 mm.
- Replaced rectangular lattice with intersecting +45/-45 degree ribs.
- Calculated vertical bottle clearance as 43.5417 mm.
- Calculated diamond field open area as 71.2419 percent.
- No Fusion runtime or physical-print validation performed.

## V13.3.1 - 2026-12-23
- Preserved V13.3 with Git tag `V13.3`.
- Added reusable Fusion draft-document identification and per-document cleanup prompts.
- Added native Fusion progress dialog reporting and elapsed time.
- Added cancellation checks between construction operations.
- Added persistent `logs/SpiceTray.log` diagnostics and previous-run preservation.
- Added progress stages for lattice, dividers, fillets, dovetails and final assembly.
- Added operation timing and traceback logging around model construction.
- No mechanical dimensions or V13.3 geometry changed.

### Diagnostic follow-up
- Fixed the Fusion `ProgressDialog.show()` call to pass the required
  `(title, message, minimumValue, maximumValue)` arguments.

## V13.4 — geometry review candidate
- Preserved V13.3.1 history; the user reports its Fusion run completed reasonably quickly.
- Set exterior corner radius to 10 mm and added continuous rounded upper rail and protected
  wall-lattice end zones.
- Added continuous divider-base beams, raised end transitions and flush 6 mm seam beams.
- Removed the dovetail construction and its unused active configuration.
- Centered both floor diamond families on the half-footprint and retained partial boundary
  ribs; added deterministic coverage, symmetry and seam-alignment tests.
- Added centered side/end diamond openings, viewport fitting at major stages, and an
  octagonal bottle visualization.
- Calculated 51.236% floor openness and 0.45625 mm per-side square-envelope fillet margin;
  clarified that the active model height is 46 mm, not the previously reported 48 mm.
- Seven pure-Python tests, compileall and Pylance syntax checks passed. Fusion geometry,
  connectivity and physical fit remain unvalidated.

## V13.5 — geometry review candidate
- Preserved V13.4 code as Git commit `b6830c4`; the user reports successful Fusion generation
  and visual review of that baseline.
- Added full-depth U-shaped perimeter reinforcement and a Fusion R5 fillet around the end
  and both corners; added mirrored strap slots and deterministic protected circular openings
  in both sidewalls, four separate end-wall zones and all three dividers.
- The later circular-perforation steering supersedes the proposed triangular, uniform circular
  and elongated patterns. Updated the cumulative design specification and agent authority.
- Ten pure-Python tests, compileall and Pylance syntax checks passed. V13.5 Fusion geometry,
  fillet creation, connectivity, clearance and physical fit remain unverified.

## V13.6 — geometry review candidate
- Preserved V13.5 in Git as `ca07b4f`; the user reports successful Fusion generation and
  visual review of V13.5.
- Replaced additive floor ribs with a separately cut 7.5 mm slab, R1 diamond corners and
  a join to protected structural members. Retained centered 3 mm ribs and 16.5 mm openings.
- Reduced the continuous upper rail to 5 mm high; added R5-profile local strap patches and
  R0.5 wall-junction blends. Revised circular patterns with at least 4 mm between openings.
- Fourteen pure-Python geometry tests and Python compilation passed. At the original V13.6
  handoff, Fusion feature details and physical fit had not been independently recorded.
- Subsequent user feedback: V13.6 printed successfully and appeared reasonably strong;
  destructive strength testing was not performed.

## V14.0 — modular geometry-review candidate
- Preserved the V13.6 worktree as Git baseline commit `4097024`.
- Added separate Fusion components for two rotated base halves, segmented side panels,
  endwall panels and three segmented swim-lane dividers.
- Reduced the lattice/foundation depth to 4 mm while retaining centered 3 mm diamond ribs,
  16.5 mm openings, R1 corners and R5 base transitions.
- Added 14 mm corner columns and configurable rectangular Z-sliding receiver/finger joints;
  set divider receiver width to 2.7 mm and local endwall receiver thickness to 5 mm.
- Added deterministic clipped Voronoi-style side/end opening rules, side-panel swoops,
  strap patches/slots, and staggered longitudinal panel joints with a center section across
  the base seam.
- Added assembled, stacked and exploded visualization paths, ghost tote/bottles, plus static
  checks for bottle height, tote clearance and printer-bed envelope.
- Static dimensions flag a 2.25 mm base-half bed overrun and 6.35 mm tray/tote width excess.
  No material-volume or opening-percentage calculations were made.
- Pylance syntax checks passed for changed Python files. Python tests could not run because
  no workspace interpreter is configured. Fusion generation, fit, slicer and V14 physical
  validation remain pending.
- First Fusion generation attempt stopped because the perimeter fillet selector searched at
  the 3 mm wall offset rather than the 8.05 mm reinforced inner edge. Updated the selector to
  use the actual inset; a rerun is still required. Made panel rail heights configurable and
  omit divider openings that would intersect section joints.

## V14.2 — selective rebuild candidate
- Preserved the previous script at commit `dc3f4f5`. Added fixed group names, active-design
  selection, independent group builders, optional direct dependencies, ownership checks,
  selective replacement and group-level progress. Visibility is managed manually in Fusion.
- Separated the column geometry from the floor on the user's instruction. Wall lightening is
  disabled, while floor lattice and strap slots remain. Geometry correction is still pending.
- Affected root-level joints are removed and reported but not recreated; mating validation,
  hardware, nested-joint handling and Fusion verification are outstanding.
- Four focused mocked selection/replacement tests and Python compilation passed. The baseline
  full test suite contains two pre-existing legacy wall-pattern errors. A first all-groups
  Fusion build reported completion. The user reports selective rebuilds appear to work;
  detailed verification, slicer and physical validation remain.
- Removed the attempted automatic dialog reopening after it failed in Fusion; restart the
  script manually for subsequent rebuilds.
- Replaced independent faceted longitudinal profiles with shared tangent arcs, full-height
  strap shoulders, and low flat center bridges. Focused tests pass; Fusion review is pending.
- Removed seam posts, relieved corner-column interiors, added keyed floor sockets and backed
  full-height endwall divider grooves. Static and mocked checks pass; Fusion review is pending.
