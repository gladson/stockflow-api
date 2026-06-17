"""Stock threshold value object — minimum and ideal stock levels."""

from dataclasses import dataclass

from inventory.domain.exceptions.domain_exceptions import ValidationException


@dataclass(frozen=True)
class StockThreshold:
    """Immutable stock threshold configuration.

    - `min_stock`: minimum quantity before low-stock alert
    - `ideal_stock`: desired quantity for restocking
    """

    min_stock: float
    ideal_stock: float

    def __post_init__(self) -> None:
        if self.min_stock < 0:
            raise ValidationException("Minimum stock cannot be negative.")
        if self.ideal_stock < 0:
            raise ValidationException("Ideal stock cannot be negative.")
        if self.min_stock > self.ideal_stock:
            raise ValidationException("Minimum stock cannot exceed ideal stock.")

    def is_below_minimum(self, current_quantity: float) -> bool:
        """Check if current quantity is below minimum threshold."""
        return current_quantity < self.min_stock

    def restock_suggestion(self, current_quantity: float) -> float:
        """Calculate how many units to restock to reach ideal level."""
        if current_quantity >= self.ideal_stock:
            return 0.0
        return self.ideal_stock - current_quantity
