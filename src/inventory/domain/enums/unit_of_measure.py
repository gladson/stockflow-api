"""Unit of measure enum for products and quantities."""

from enum import StrEnum


class UnitOfMeasure(StrEnum):
    """Standard units for inventory items."""

    UN = "UN"    # Units / pieces
    KG = "KG"    # Kilograms
    L = "L"      # Liters
    CX = "CX"    # Box / pack
    PCT = "PCT"  # Package
