"""Pydantic schemas for supplier HTTP requests/responses."""

import uuid

from pydantic import BaseModel, Field


class SupplierCreateRequest(BaseModel):
    """Schema for POST /suppliers."""
    name: str = Field(..., min_length=1, max_length=255)
    cnpj: str | None = None
    email: str | None = None
    phone: str | None = None


class SupplierResponse(BaseModel):
    """Schema for supplier responses."""
    id: uuid.UUID
    name: str
    cnpj: str | None = None
    email: str | None = None
    phone: str | None = None
    is_active: bool
    supplied_product_ids: list[uuid.UUID] = []

    model_config = {"from_attributes": True}


class SupplierListResponse(BaseModel):
    """Schema for GET /suppliers."""
    success: bool = True
    errors: list[str] = []
    suppliers: list[SupplierResponse] = []
