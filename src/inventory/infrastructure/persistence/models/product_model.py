"""SQLAlchemy ORM model for products table."""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Text, Boolean, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from inventory.infrastructure.persistence.database import Base


class ProductModel(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    sku: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    category_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("categories.id", ondelete="SET NULL"), nullable=True
    )
    unit_of_measure: Mapped[str] = mapped_column(String(10), nullable=False, default="UN")
    cost_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0"))
    selling_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=Decimal("0"))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    category: Mapped[Optional["CategoryModel"]] = relationship("CategoryModel", back_populates="products")
    stock_item: Mapped[Optional["StockItemModel"]] = relationship(
        "StockItemModel", back_populates="product", uselist=False
    )

    @classmethod
    def from_domain(cls, product) -> "ProductModel":
        """Convert domain Product entity to ORM model."""
        from inventory.domain.entities.product import Product
        return cls(
            id=str(product.id),
            sku=str(product.sku),
            name=product.name,
            description=product.description,
            category_id=str(product.category_id) if product.category_id else None,
            unit_of_measure=product.unit_of_measure.value,
            cost_price=product.cost_price.amount,
            selling_price=product.selling_price.amount,
            is_active=product.is_active,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )

    def to_domain(self, category_id: Optional[uuid.UUID] = None) -> "Product":
        """Convert ORM model to domain Product entity."""
        from inventory.domain.entities.product import Product
        from inventory.domain.value_objects.sku import SKU
        from inventory.domain.value_objects.money import Money
        from inventory.domain.enums.unit_of_measure import UnitOfMeasure

        return Product(
            id=uuid.UUID(self.id),
            sku=SKU(self.sku),
            name=self.name,
            description=self.description or "",
            category_id=category_id or (uuid.UUID(self.category_id) if self.category_id else None),
            unit_of_measure=UnitOfMeasure(self.unit_of_measure),
            cost_price=Money(amount=self.cost_price),
            selling_price=Money(amount=self.selling_price),
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )
