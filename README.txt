SpiceTray V2 - modular Fusion Python script

Extract all seven Python files into your existing SpiceTray script folder,
replacing SpiceTray.py. Keep your existing SpiceTray.manifest.
Run from Fusion's Scripts and Add-Ins dialog. Edit settings.py to experiment.
Each run creates a new document and reloads the helper modules.

This is an experimental prototype. Python syntax was checked, but Fusion API
execution and physical fit have not been tested. If a feature fails, the
error dialog identifies its stage. Disable features in settings.py to isolate
problems. Inspect the stacking joint in section view and the slicer's overhang
preview before printing; localized keys and the hollow rim may require bridging
or support. The current lattice uses full diamonds only. Handle curves are
approximated by short line segments.

V3: flat solid underside with full-height tapered locating perimeter;
local vertical keys and matching pockets. Centered diamond grid in both
wall axes before handle exclusions. No partial diamonds. The two grid
phases are compared and the one with more complete holes is used.
Fusion execution and physical fit have not been tested.

V4: Rounded diamond openings using circular arcs. DIAMOND_RADIUS defaults to 1.5 mm; set to 0 for sharp corners. Existing grid spacing and stacking geometry retained.
