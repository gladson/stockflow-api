"""Product domain entity."""

import uuid
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Optional

from inventory.domain.entities.base_entity import BaseEntity
from inventory.domain.value_objects.sku import SKU
from inventory.domain.value_objects.money import Money
from inventory.domain.enums.unit_of_measure import UnitOfMeasure
from inventory.domain.exceptions.domain_exceptions import ValidationException


@dataclass(kw_only=True, eq=False)
class Product(BaseEntity):
    """Product in the inventory catalog.

    A product has a unique SKU, belongs to a category, and carries pricing information.
    Products can be activated or deactivated (soft-delete).
    """

    sku: SKU
    name: str
    description: str = ""
    category_id: Optional[uuid.UUID] = None
    unit_of_measure: UnitOfMeasure = UnitOfMeasure.UN
    cost_price: Money = field(default_factory=lambda: Money.zero())
    selling_price: Money = field(default_factory=lambda: Money.zero())
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationException("Product name cannot be empty.")
        if self.selling_price < self.cost_price:
            raise ValidationException("Selling price cannot be lower than cost price.")

    def activate(self) -> None:
        """Activate the product for operations."""
        if self.is_active:
            return
        self.is_active = True
        self.touch()

    def deactivate(self) -> None:
        """Deactivate the product (soft-delete)."""
        if not self.is_active:
            return
        self.is_active = False
        self.touch()

    def update_prices(self, cost: Money, selling: Money) -> None:
        """Update cost and selling prices."""
        if selling < cost:
            raise ValidationException("Selling price cannot be lower than cost price.")
        self.cost_price = cost
        self.selling_price = selling
        self.touch()

    def calculate_margin(self) -> Money:
        """Calculate profit margin (selling - cost)."""
        return self.selling_price - self.cost_price

    def calculate_margin_percent(self) -> Decimal:
        """Calculate margin as percentage of selling price."""
        if self.selling_price.amount == 0:
            return Decimal("0")
        margin = self.calculate_margin()
        return (margin.amount / self.selling_price.amount) * Decimal("100")
