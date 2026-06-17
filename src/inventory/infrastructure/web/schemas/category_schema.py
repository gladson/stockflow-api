"""Pydantic schemas for category HTTP requests/responses."""

import uuid
from typing import Optional

from pydantic import BaseModel, Field


class CategoryCreateRequest(BaseModel):
    """Schema for POST /categories."""
    name: str = Field(..., min_length=1, max_length=255)
    description: str = ""
    parent_id: uuid.UUID | None = None


class CategoryResponse(BaseModel):
    """Schema for category responses."""
    id: uuid.UUID
    name: str
    description: str
    parent_id: uuid.UUID | None = None
    is_active: bool
    children: list["CategoryResponse"] = []

    model_config = {"from_attributes": True}


class CategoryListResponse(BaseModel):
    """Schema for GET /categories."""
    success: bool = True
    errors: list[str] = []
    categories: list[CategoryResponse] = []


class CategoryTreeResponse(BaseModel):
    """Schema for GET /categories/tree."""
    success: bool = True
    errors: list[str] = []
    tree: list[CategoryResponse] = []
