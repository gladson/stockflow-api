"""StockItem domain entity — inventory level for a product."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from inventory.domain.entities.base_entity import BaseEntity
from inventory.domain.value_objects.stock_threshold import StockThreshold
from inventory.domain.exceptions.stock_exceptions import InsufficientStockException


@dataclass(kw_only=True, eq=False)
class StockItem(BaseEntity):
    """Inventory item tracking quantity for a single product.

    StockItem has a 1:1 relationship with Product. It tracks the current quantity,
    minimum/ideal thresholds, and the timestamp of the last movement.
    """

    product_id: uuid.UUID
    quantity: float = 0.0
    threshold: StockThreshold = field(default_factory=lambda: StockThreshold(min_stock=0, ideal_stock=0))
    location: Optional[str] = None
    last_movement_at: Optional[datetime] = None

    def is_low_stock(self) -> bool:
        """Check if current quantity is below the minimum threshold."""
        return self.threshold.is_below_minimum(self.quantity)

    def can_fulfill(self, requested_quantity: float) -> bool:
        """Check if there is enough stock to fulfill a request."""
        return self.quantity >= requested_quantity

    def add_quantity(self, amount: float) -> None:
        """Add quantity to stock (e.g., purchase received)."""
        if amount <= 0:
            raise ValueError("Amount to add must be positive.")
        self.quantity += amount
        self.last_movement_at = datetime.now(timezone.utc)
        self.touch()

    def remove_quantity(self, amount: float) -> None:
        """Remove quantity from stock (e.g., sale or consumption)."""
        if amount <= 0:
            raise ValueError("Amount to remove must be positive.")
        if not self.can_fulfill(amount):
            raise InsufficientStockException(
                product_name=f"product_id={self.product_id}",
                requested=amount,
                available=self.quantity,
            )
        self.quantity -= amount
        self.last_movement_at = datetime.now(timezone.utc)
        self.touch()

    def reserve(self, amount: float) -> None:
        """Reserve stock (reduce available without a movement)."""
        if not self.can_fulfill(amount):
            raise InsufficientStockException(
                product_name=f"product_id={self.product_id}",
                requested=amount,
                available=self.quantity,
            )
        self.quantity -= amount
        self.touch()

    def release(self, amount: float) -> None:
        """Release reserved stock back to available."""
        self.quantity += amount
        self.touch()

    def restock_suggestion(self) -> float:
        """How many units to order to reach ideal stock level."""
        return self.threshold.restock_suggestion(self.quantity)

    def update_thresholds(self, min_stock: float, ideal_stock: float) -> None:
        """Update minimum and ideal stock thresholds."""
        self.threshold = StockThreshold(min_stock=min_stock, ideal_stock=ideal_stock)
        self.touch()
