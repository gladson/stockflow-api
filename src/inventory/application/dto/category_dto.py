"""DTOs for category use cases."""

import uuid
from dataclasses import dataclass, field
from typing import Optional

from inventory.application.dto.base_dto import BaseOutputDTO


@dataclass
class CategoryOutputDTO(BaseOutputDTO):
    """Category data returned to callers."""
    id: uuid.UUID | None = None
    name: str = ""
    description: str = ""
    parent_id: uuid.UUID | None = None
    is_active: bool = True
    children: list["CategoryOutputDTO"] = field(default_factory=list)


@dataclass
class CreateCategoryInputDTO:
    """Input for creating a category."""
    name: str
    description: str = ""
    parent_id: uuid.UUID | None = None


@dataclass
class ListCategoriesOutputDTO(BaseOutputDTO):
    """Category list result."""
    categories: list[CategoryOutputDTO] = field(default_factory=list)


@dataclass
class CategoryTreeOutputDTO(BaseOutputDTO):
    """Hierarchical category tree."""
    tree: list[CategoryOutputDTO] = field(default_factory=list)
