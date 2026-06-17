"""SQLAlchemy ORM model for stock_items table."""

import uuid
from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Float, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from inventory.infrastructure.persistence.database import Base

if TYPE_CHECKING:
    from inventory.infrastructure.persistence.models.product_model import ProductModel


class StockItemModel(Base):
    __tablename__ = "stock_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("products.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    quantity: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    min_stock: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    ideal_stock: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    last_movement_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    product: Mapped["ProductModel"] = relationship("ProductModel", back_populates="stock_item")

    @classmethod
    def from_domain(cls, stock_item) -> "StockItemModel":
        """Convert domain StockItem entity to ORM model."""
        return cls(
            id=str(stock_item.id),
            product_id=str(stock_item.product_id),
            quantity=stock_item.quantity,
            min_stock=stock_item.threshold.min_stock,
            ideal_stock=stock_item.threshold.ideal_stock,
            location=stock_item.location,
            last_movement_at=stock_item.last_movement_at,
            created_at=stock_item.created_at,
            updated_at=stock_item.updated_at,
        )

    def to_domain(self) -> "StockItem":
        """Convert ORM model to domain StockItem entity."""
        import uuid as _uuid
        from inventory.domain.entities.stock_item import StockItem
        from inventory.domain.value_objects.stock_threshold import StockThreshold

        return StockItem(
            id=_uuid.UUID(self.id),
            product_id=_uuid.UUID(self.product_id),
            quantity=self.quantity,
            threshold=StockThreshold(min_stock=self.min_stock, ideal_stock=self.ideal_stock),
            location=self.location,
            last_movement_at=self.last_movement_at,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )
