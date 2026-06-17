"""Pydantic schemas for stock HTTP requests/responses."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class StockAddRequest(BaseModel):
    """Schema for POST /stock/add."""
    product_id: uuid.UUID
    quantity: float = Field(..., gt=0)
    unit_price: Decimal | None = None
    reason: str = ""
    supplier_id: uuid.UUID | None = None


class StockRemoveRequest(BaseModel):
    """Schema for POST /stock/remove."""
    product_id: uuid.UUID
    quantity: float = Field(..., gt=0)
    reason: str = ""


class StockAdjustRequest(BaseModel):
    """Schema for POST /stock/adjust."""
    product_id: uuid.UUID
    quantity: float
    reason: str = Field(..., min_length=1)


class StockItemResponse(BaseModel):
    """Schema for stock item responses."""
    id: uuid.UUID
    product_id: uuid.UUID
    product_name: str
    product_sku: str
    quantity: float
    min_stock: float
    ideal_stock: float
    location: str | None = None
    last_movement_at: datetime | None = None

    model_config = {"from_attributes": True}


class StockMovementResponse(BaseModel):
    """Schema for stock movement responses."""
    id: uuid.UUID
    product_id: uuid.UUID
    movement_type: str
    quantity: float
    unit_price: Decimal | None = None
    reason: str
    supplier_id: uuid.UUID | None = None
    user_id: uuid.UUID | None = None
    created_at: datetime | None = None


class StockOperationResponse(BaseModel):
    """Schema for stock operation results."""
    success: bool
    errors: list[str] = []
    stock_item: StockItemResponse | None = None
    movement: StockMovementResponse | None = None


class LowStockListResponse(BaseModel):
    """Schema for GET /stock/low."""
    success: bool
    errors: list[str] = []
    items: list[StockItemResponse] = []
