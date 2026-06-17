"""SQLAlchemy ORM model for categories table."""

import uuid
from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from inventory.infrastructure.persistence.database import Base

if TYPE_CHECKING:
    from inventory.infrastructure.persistence.models.product_model import ProductModel


class CategoryModel(Base):
    __tablename__ = "categories"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    parent_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    # Self-referential relationship for hierarchy
    parent: Mapped[Optional["CategoryModel"]] = relationship(
        "CategoryModel", remote_side="CategoryModel.id", back_populates="children"
    )
    children: Mapped[list["CategoryModel"]] = relationship(
        "CategoryModel", back_populates="parent", cascade="all, delete-orphan"
    )

    # Products in this category
    products: Mapped[list["ProductModel"]] = relationship(
        "ProductModel", back_populates="category"
    )

    @classmethod
    def from_domain(cls, category) -> "CategoryModel":
        """Convert domain Category entity to ORM model."""
        return cls(
            id=str(category.id),
            name=category.name,
            description=category.description,
            parent_id=str(category.parent_id) if category.parent_id else None,
            is_active=category.is_active,
            created_at=category.created_at,
            updated_at=category.updated_at,
        )

    def to_domain(self) -> "Category":
        """Convert ORM model to domain Category entity."""
        import uuid as _uuid
        from inventory.domain.entities.category import Category

        return Category(
            id=_uuid.UUID(self.id),
            name=self.name,
            description=self.description or "",
            parent_id=_uuid.UUID(self.parent_id) if self.parent_id else None,
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at,
            children=[child.to_domain() for child in (self.children or [])],
        )
