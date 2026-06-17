"""SQLAlchemy ORM model for stock_movements table — immutable audit log."""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import String, Float, Numeric, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from inventory.infrastructure.persistence.database import Base


class StockMovementModel(Base):
    __tablename__ = "stock_movements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    product_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("products.id"), nullable=False, index=True
    )
    movement_type: Mapped[str] = mapped_column(String(20), nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    unit_price: Mapped[Optional[Decimal]] = mapped_column(Numeric(12, 2), nullable=True)
    reason: Mapped[str] = mapped_column(Text, default="")
    supplier_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("suppliers.id"), nullable=True
    )
    user_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), nullable=False
    )
    # No updated_at — stock movements are immutable

    @classmethod
    def from_domain(cls, movement) -> "StockMovementModel":
        """Convert domain StockMovement entity to ORM model."""
        return cls(
            id=str(movement.id),
            product_id=str(movement.product_id),
            movement_type=movement.movement_type.value,
            quantity=movement.quantity,
            unit_price=movement.unit_price,
            reason=movement.reason,
            supplier_id=str(movement.supplier_id) if movement.supplier_id else None,
            user_id=str(movement.user_id) if movement.user_id else None,
            created_at=movement.created_at,
        )

    def to_domain(self) -> "StockMovement":
        """Convert ORM model to domain StockMovement entity."""
        import uuid as _uuid
        from inventory.domain.entities.stock_movement import StockMovement
        from inventory.domain.enums.movement_type import MovementType

        return StockMovement(
            id=_uuid.UUID(self.id),
            product_id=_uuid.UUID(self.product_id),
            movement_type=MovementType(self.movement_type),
            quantity=self.quantity,
            reason=self.reason or "",
            unit_price=self.unit_price,
            supplier_id=_uuid.UUID(self.supplier_id) if self.supplier_id else None,
            user_id=_uuid.UUID(self.user_id) if self.user_id else None,
            created_at=self.created_at,
            _is_recorded=True,  # Already persisted
        )
