"""Compatibility imports for the assembly dispatcher; geometry lives in components."""

import math

import adsk.core

from .. import config as S

from ..geometry.modular import (
    butterfly_pad_envelope,
    butterfly_profile,
    corner_column_geometry,
    corner_key_rectangles,
    endwall_dishes,
    divider_organic_profile,
    endwall_height,
    endwall_profile,
    finger_tenons,
    foundation_profile,
    longitudinal_profile,
    side_organic_profile,
    panel_segments,
    static_clearance_summary,
    voronoi_openings,
)

from . import layer as legacy

from .components.common import (
    _placement,
    _rotation_x,
    _rotation_cyclic,
    _component,
    _cut_rectangles,
    _panel_occurrence,
)

from .components.floor import (
    _global_finger_slots,
    _base_slots,
    _foundation,
    _build_base,
)

from .components.corners import (
    _corner_receiver_rectangles,
    _corner_column,
    _corner_cove,
)

from .components.panel_geometry import (
    _outline_points,
    _new_panel_body,
    _new_longitudinal_panel_body,
    _chamfer_finger_tips,
    _cut_panel_polygons,
)

from .components.end_wall import (
    _end_panel_body,
    _end_panel,
)

from .components.reveals import (
    _reveal_chamfer,
    _panel_seam_reveal,
    corner_receiver_reveal,
)

from .components.butterflies import (
    _draw_butterfly,
    _cut_butterflies,
    _butterfly_key,
    _loft_divider_pad,
    _butterfly_pads,
    _side_butterfly_pads,
)

from .components.side_wall import (
    _strap_patch,
    _round_side_top,
    _side_panel,
)

from .components.swim_lane import (
    _round_divider_top,
    _divider_panel,
)

from .components.references import (
    _tote,
    _bottles,
)

def _build_layer(model):
    if model.tracker:
        model.tracker.stage("V14 modular assembly", "Generating modular base halves")
    base = _build_base(model)
    second = model.root.occurrences.addExistingComponent(
        base.component,
        legacy.transform(S.ASSEMBLED_LENGTH, S.LAYER_WIDTH, 0, math.pi),
    )
    second.component.name = "Rotated identical base half"

    side_sections = panel_segments(
        S.CORNER_COLUMN_LENGTH,
        S.ASSEMBLED_LENGTH-S.CORNER_COLUMN_LENGTH,
        fractions=S.SIDE_PANEL_SECTION_FRACTIONS,
    )
    divider_sections = panel_segments(
        S.DIVIDER_PANEL_START,
        S.ASSEMBLED_LENGTH-S.DIVIDER_PANEL_START,
        fractions=S.DIVIDER_PANEL_SECTION_FRACTIONS,
    )
    for side in ("near", "far"):
        for start, end in side_sections:
            _side_panel(model, start, end, side, S.SHOW_EXPLODED)

    _end_panel(model, S.SHOW_EXPLODED)
    far_end_rotation = adsk.core.Matrix3D.create()
    far_axis = adsk.core.Vector3D.create(1, -1, -1)
    far_axis.normalize()
    far_end_rotation.setToRotation(
        2*math.pi/3, far_axis,
        adsk.core.Point3D.create(0, 0, 0),
    )
    _panel_occurrence(
        model, "Opposite end wall panel",
        S.ASSEMBLED_LENGTH+(8 if S.SHOW_EXPLODED else 0),
        S.LAYER_WIDTH-S.CORNER_COLUMN_LENGTH,
        S.FLOOR_THICKNESS+(8 if S.SHOW_EXPLODED else 0),
        far_end_rotation,
        lambda: _end_panel_body(model),
    )

    for index in range(S.SWIM_LANE_COUNT-1):
        for start, end in divider_sections:
            _divider_panel(
                model, start, end, index, S.SHOW_EXPLODED
            )

    if S.SHOW_BOTTLES:
        _bottles(model)
    if model.tracker:
        model.tracker.stage("V14 modular assembly", "Assembly geometry complete")
    model.app.activeViewport.fit()
    model.app.activeViewport.refresh()
    adsk.doEvents()

def create(model):
    root = model.root
    if S.PART not in ("assembled", "stacked"):
        raise ValueError("V14 PART must be 'assembled' or 'stacked'")
    summary = static_clearance_summary()
    if model.tracker:
        model.tracker.stage(
            "Static dimension review",
            "Static dimensions only; Fusion fit and printing remain unverified",
        )
        model.tracker.log.operation_complete(
            "Static dimension review",
            (
                f"Base fits bed={summary['base_fits_printer_bed']}; "
                f"tote width interference={summary['tote_width_interference']:.2f} mm; "
                f"bottle vertical clearance={summary['bottle_vertical_clearance']:.3f} mm; "
                f"three-layer tote lid clearance={summary['tote_lid_clearance']:.3f} mm"
            ),
            0.0,
        )
    layer_offsets = (
        (0, S.LAYER_PITCH, 2*S.LAYER_PITCH)
        if S.PART == "stacked" else (0,)
    )
    try:
        for index, z in enumerate(layer_offsets, start=1):
            layer = _component(root, f"Modular layer {index}", z=z)
            previous = model.root
            model.root = layer.component
            try:
                _build_layer(model)
            finally:
                model.root = previous
        if S.SHOW_TOTE:
            _tote(model)
    finally:
        model.root = root
