"""Static V13.2 inventory allocation and insertion-clearance sensitivity."""

from collections import OrderedDict


INVENTORY_MM = OrderedDict([
    (53.975, 7),
    (57.150, 5),
    (82.550, 1),
    (101.600, 3),
    (104.775, 7),
    (107.950, 4),
    (114.300, 6),
    (117.475, 5),
    (127.000, 1),
    (130.175, 1),
    (133.350, 1),
])


TARGET_CLEARANCE_MM = 1.0


def capacity_by_size(clearance_mm):
    sizes = (
        (120.0, 12),
        (110.0, 18),
        (90.0, 6),
    )
    return {
        size: count
        for size, count in sizes
        if clearance_mm <= size
    }


def allocation_summary(clearance_mm=TARGET_CLEARANCE_MM):
    unaccommodated = {
        length: quantity
        for length, quantity in INVENTORY_MM.items()
        if length >= 127.0
    }
    return {
        "clearance_mm": clearance_mm,
        "target_bottle_count": sum(
            quantity for length, quantity in INVENTORY_MM.items()
            if length < 127.0
        ),
        "unaccommodated": unaccommodated,
        "unaccommodated_count": sum(unaccommodated.values()),
        "spare_target_compartments": 0,
        "compartment_capacity": {
            "120_mm": 12,
            "110_mm": 18,
            "90_mm": 6,
        },
        "all_target_at_1_or_2_mm": clearance_mm in (1.0, 2.0),
        "all_target_at_3_mm": False,
    }
