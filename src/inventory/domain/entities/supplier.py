"""Supplier domain entity."""

import uuid
from dataclasses import dataclass, field
from typing import Optional

from inventory.domain.entities.base_entity import BaseEntity
from inventory.domain.value_objects.email import Email
from inventory.domain.value_objects.cnpj import CNPJ
from inventory.domain.value_objects.phone import Phone
from inventory.domain.exceptions.domain_exceptions import ValidationException


@dataclass(kw_only=True, eq=False)
class Supplier(BaseEntity):
    """Supplier that provides products.

    A supplier can supply multiple products (N:N relationship).
    """

    name: str
    cnpj: Optional[CNPJ] = None
    email: Optional[Email] = None
    phone: Optional[Phone] = None
    is_active: bool = True
    # Not persisted directly — managed via supplier_products table
    supplied_product_ids: list[uuid.UUID] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationException("Supplier name cannot be empty.")

    def link_product(self, product_id: uuid.UUID) -> None:
        """Link a product to this supplier."""
        if product_id not in self.supplied_product_ids:
            self.supplied_product_ids.append(product_id)
            self.touch()

    def unlink_product(self, product_id: uuid.UUID) -> None:
        """Unlink a product from this supplier."""
        if product_id in self.supplied_product_ids:
            self.supplied_product_ids.remove(product_id)
            self.touch()

    def supplies_product(self, product_id: uuid.UUID) -> bool:
        """Check if this supplier provides a specific product."""
        return product_id in self.supplied_product_ids

    def activate(self) -> None:
        """Activate the supplier."""
        self.is_active = True
        self.touch()

    def deactivate(self) -> None:
        """Deactivate the supplier."""
        self.is_active = False
        self.touch()
