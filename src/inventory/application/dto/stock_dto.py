"""DTOs for stock use cases."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional

from inventory.application.dto.base_dto import BaseOutputDTO


@dataclass
class StockItemOutputDTO(BaseOutputDTO):
    """Stock item data returned to callers."""
    id: uuid.UUID | None = None
    product_id: uuid.UUID | None = None
    product_name: str = ""
    product_sku: str = ""
    quantity: float = 0.0
    min_stock: float = 0.0
    ideal_stock: float = 0.0
    location: str | None = None
    last_movement_at: datetime | None = None


@dataclass
class StockMovementOutputDTO(BaseOutputDTO):
    """Stock movement data returned to callers."""
    id: uuid.UUID | None = None
    product_id: uuid.UUID | None = None
    movement_type: str = ""
    quantity: float = 0.0
    unit_price: Decimal | None = None
    reason: str = ""
    supplier_id: uuid.UUID | None = None
    user_id: uuid.UUID | None = None
    created_at: datetime | None = None


# --- Add Stock ---

@dataclass
class AddStockInputDTO:
    """Input for registering a stock entry."""
    product_id: uuid.UUID
    quantity: float
    unit_price: Decimal | None = None
    reason: str = ""
    supplier_id: uuid.UUID | None = None
    user_id: uuid.UUID | None = None


@dataclass
class AddStockOutputDTO(BaseOutputDTO):
    """Result of a stock entry operation."""
    stock_item: StockItemOutputDTO | None = None
    movement: StockMovementOutputDTO | None = None


# --- Remove Stock ---

@dataclass
class RemoveStockInputDTO:
    """Input for registering a stock exit."""
    product_id: uuid.UUID
    quantity: float
    reason: str = ""
    user_id: uuid.UUID | None = None


@dataclass
class RemoveStockOutputDTO(BaseOutputDTO):
    """Result of a stock exit operation."""
    stock_item: StockItemOutputDTO | None = None
    movement: StockMovementOutputDTO | None = None


# --- Get Stock Level ---

@dataclass
class GetStockLevelInputDTO:
    """Input for querying stock level of a product."""
    product_id: uuid.UUID


# --- List Low Stock ---

@dataclass
class ListLowStockOutputDTO(BaseOutputDTO):
    """List of products with low stock."""
    items: list[StockItemOutputDTO] = field(default_factory=list)


# --- Movement History ---

@dataclass
class GetMovementHistoryInputDTO:
    """Input for querying movement history."""
    product_id: uuid.UUID
    skip: int = 0
    limit: int = 100


@dataclass
class GetMovementHistoryOutputDTO(BaseOutputDTO):
    """Movement history result."""
    movements: list[StockMovementOutputDTO] = field(default_factory=list)
    total: int = 0
