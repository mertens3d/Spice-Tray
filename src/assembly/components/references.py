"""Ghost bottles and tote reference geometry."""

from ... import config as S
from .. import layer as legacy
from .common import _component

def _tote(model):
    occurrence = _component(
        model.root, "Ghost tote",
        (S.ASSEMBLED_LENGTH-S.TOTE_LENGTH)/2-S.TOTE_WALL,
        (S.LAYER_WIDTH-S.TOTE_WIDTH)/2-S.TOTE_WALL,
        -S.TOTE_WALL,
    )
    previous = model.root
    model.root = occurrence.component
    try:
        outer = model.rect(
            0, 0, S.TOTE_LENGTH+2*S.TOTE_WALL,
            S.TOTE_WIDTH+2*S.TOTE_WALL, 0,
        )
        model.extrude(
            outer, S.TOTE_HEIGHT+S.TOTE_WALL,
            model.ops.NewBodyFeatureOperation,
        )
        inner = model.rect(
            S.TOTE_WALL, S.TOTE_WALL, S.TOTE_LENGTH,
            S.TOTE_WIDTH, S.TOTE_HEIGHT+S.TOTE_WALL,
        )
        model.extrude(
            inner, -S.TOTE_HEIGHT,
            model.ops.CutFeatureOperation,
        )
        for body in model.root.bRepBodies:
            body.opacity = 0.12
    finally:
        model.root = previous

def _bottles(model):
    mixes = ((133.350, 114.300), (117.475, 107.950),
             (104.775, 82.550), (82.550, 53.975))
    centers = legacy.swim_lane_centers()
    for lane, lengths in enumerate(mixes):
        x = S.HALF_END_WALL+S.PANEL_THICKNESS+1
        for index, length in enumerate(lengths):
            occurrence = _component(
                model.root, f"Ghost bottle L{lane+1}-{index+1}",
                x, centers[lane], S.FLOOR_THICKNESS+S.MOCK_DIAMETER/2,
            )
            previous = model.root
            model.root = occurrence.component
            try:
                legacy.bottle(model, length)
                for body in model.root.bRepBodies:
                    body.opacity = S.BOTTLE_OPACITY
            finally:
                model.root = previous
            x += length+5
