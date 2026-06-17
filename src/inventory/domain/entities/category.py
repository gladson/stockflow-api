"""Category domain entity — hierarchical."""

import uuid
from dataclasses import dataclass, field
from typing import Optional

from inventory.domain.entities.base_entity import BaseEntity
from inventory.domain.exceptions.domain_exceptions import ValidationException


@dataclass(kw_only=True, eq=False)
class Category(BaseEntity):
    """Product category with optional hierarchical parent.

    Categories can be nested (parent/children). A category can be deactivated
    only if it has no active products linked to it.
    """

    name: str
    description: str = ""
    parent_id: Optional[uuid.UUID] = None
    is_active: bool = True
    # Not persisted — populated by repository when needed
    children: list["Category"] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationException("Category name cannot be empty.")

    def add_child(self, child: "Category") -> None:
        """Add a subcategory."""
        if child.parent_id != self.id:
            child.parent_id = self.id
        if child not in self.children:
            self.children.append(child)

    def is_root(self) -> bool:
        """Check if this is a root-level category (no parent)."""
        return self.parent_id is None

    def has_children(self) -> bool:
        """Check if this category has subcategories."""
        return len(self.children) > 0

    def activate(self) -> None:
        """Activate the category."""
        self.is_active = True
        self.touch()

    def deactivate(self) -> None:
        """Deactivate the category."""
        self.is_active = False
        self.touch()
