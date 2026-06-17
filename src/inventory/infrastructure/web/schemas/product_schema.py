"""Pydantic schemas for product HTTP requests/responses."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class ProductCreateRequest(BaseModel):
    """Schema for POST /products."""
    sku: str = Field(..., min_length=3, max_length=30, description="Product SKU")
    name: str = Field(..., min_length=1, max_length=255)
    description: str = ""
    category_id: uuid.UUID | None = None
    unit_of_measure: str = "UN"
    cost_price: Decimal = Decimal("0")
    selling_price: Decimal = Decimal("0")


class ProductUpdateRequest(BaseModel):
    """Schema for PUT /products/{id}."""
    name: str | None = None
    description: str | None = None
    category_id: uuid.UUID | None = None
    unit_of_measure: str | None = None
    cost_price: Decimal | None = None
    selling_price: Decimal | None = None
    is_active: bool | None = None


class ProductResponse(BaseModel):
    """Schema for product responses."""
    id: uuid.UUID
    sku: str
    name: str
    description: str
    category_id: uuid.UUID | None = None
    unit_of_measure: str
    cost_price: Decimal
    selling_price: Decimal
    is_active: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class ProductListResponse(BaseModel):
    """Schema for GET /products."""
    products: list[ProductResponse]
    total: int
