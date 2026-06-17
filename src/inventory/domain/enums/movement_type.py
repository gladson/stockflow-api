"""Movement type enum for stock operations."""

from enum import StrEnum


class MovementType(StrEnum):
    """Type of stock movement — immutable after recording."""

    IN = "IN"              # Stock entry (purchase, return)
    OUT = "OUT"            # Stock exit (sale, consumption)
    TRANSFER = "TRANSFER"  # Transfer between locations
    ADJUSTMENT = "ADJUSTMENT"  # Inventory adjustment (correction)
