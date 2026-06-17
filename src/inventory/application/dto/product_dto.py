"""DTOs for product use cases."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional

from inventory.application.dto.base_dto import BaseOutputDTO


@dataclass
class ProductOutputDTO(BaseOutputDTO):
    """Product data returned to callers."""
    id: uuid.UUID | None = None
    sku: str = ""
    name: str = ""
    description: str = ""
    category_id: uuid.UUID | None = None
    unit_of_measure: str = "UN"
    cost_price: Decimal = Decimal("0")
    selling_price: Decimal = Decimal("0")
    is_active: bool = True
    created_at: datetime | None = None
    updated_at: datetime | None = None


@dataclass
class CreateProductInputDTO:
    """Input for creating a product."""
    sku: str
    name: str
    description: str = ""
    category_id: uuid.UUID | None = None
    unit_of_measure: str = "UN"
    cost_price: Decimal = Decimal("0")
    selling_price: Decimal = Decimal("0")


@dataclass
class UpdateProductInputDTO:
    """Input for updating a product."""
    id: uuid.UUID
    name: str | None = None
    description: str | None = None
    category_id: uuid.UUID | None = None
    unit_of_measure: str | None = None
    cost_price: Decimal | None = None
    selling_price: Decimal | None = None
    is_active: bool | None = None


@dataclass
class GetProductInputDTO:
    """Input for fetching a single product."""
    id: uuid.UUID


@dataclass
class ListProductsInputDTO:
    """Input for listing products with filters."""
    active_only: bool = True
    category_id: uuid.UUID | None = None
    search: str | None = None
    skip: int = 0
    limit: int = 100


@dataclass
class ListProductsOutputDTO(BaseOutputDTO):
    """Product list result."""
    products: list[ProductOutputDTO] = field(default_factory=list)
    total: int = 0
