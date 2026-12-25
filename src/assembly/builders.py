"""Dispatch independent component-group rebuilds."""

from . import hardware, modular, names, parts

BUILDERS = {
    names.FLOOR: parts.floor,
    names.COLUMNS: parts.columns,
    names.SIDEWALLS: parts.sidewalls,
    names.END_WALLS: parts.end_walls,
    names.DIVIDERS: parts.dividers,
    names.BRIDGES: parts.bridges,
    names.HARDWARE: hardware.hardware,
    names.BOTTLES: parts.bottles,
    names.TOTE: modular._tote,
}
