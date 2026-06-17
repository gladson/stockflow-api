"""StockMovement domain entity — immutable audit record."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional

from inventory.domain.entities.base_entity import BaseEntity
from inventory.domain.enums.movement_type import MovementType
from inventory.domain.exceptions.stock_exceptions import StockMovementAlreadyRecordedException


@dataclass(kw_only=True, eq=False)
class StockMovement(BaseEntity):
    """Immutable record of a stock movement.

    Once created, a StockMovement cannot be modified — it represents
    an auditable fact in the inventory history. There is no `updated_at`
    concept for movements.
    """

    product_id: uuid.UUID
    movement_type: MovementType
    quantity: float
    reason: str = ""
    unit_price: Optional[Decimal] = None
    supplier_id: Optional[uuid.UUID] = None
    user_id: Optional[uuid.UUID] = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    _is_recorded: bool = field(default=False, repr=False)

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("Movement quantity must be positive.")

    @classmethod
    def create_in(
        cls,
        product_id: uuid.UUID,
        quantity: float,
        unit_price: Optional[Decimal] = None,
        reason: str = "",
        supplier_id: Optional[uuid.UUID] = None,
        user_id: Optional[uuid.UUID] = None,
    ) -> "StockMovement":
        """Factory for an IN movement."""
        return cls(
            product_id=product_id,
            movement_type=MovementType.IN,
            quantity=quantity,
            unit_price=unit_price,
            reason=reason,
            supplier_id=supplier_id,
            user_id=user_id,
        )

    @classmethod
    def create_out(
        cls,
        product_id: uuid.UUID,
        quantity: float,
        reason: str = "",
        user_id: Optional[uuid.UUID] = None,
    ) -> "StockMovement":
        """Factory for an OUT movement."""
        return cls(
            product_id=product_id,
            movement_type=MovementType.OUT,
            quantity=quantity,
            reason=reason,
            user_id=user_id,
        )

    @classmethod
    def create_adjustment(
        cls,
        product_id: uuid.UUID,
        quantity: float,
        reason: str,
        user_id: Optional[uuid.UUID] = None,
    ) -> "StockMovement":
        """Factory for an ADJUSTMENT movement (reason is required)."""
        if not reason.strip():
            raise ValueError("Adjustment reason is required.")
        return cls(
            product_id=product_id,
            movement_type=MovementType.ADJUSTMENT,
            quantity=quantity,
            reason=reason,
            user_id=user_id,
        )

    @classmethod
    def create_transfer(
        cls,
        product_id: uuid.UUID,
        quantity: float,
        reason: str = "",
        user_id: Optional[uuid.UUID] = None,
    ) -> "StockMovement":
        """Factory for a TRANSFER movement."""
        return cls(
            product_id=product_id,
            movement_type=MovementType.TRANSFER,
            quantity=quantity,
            reason=reason,
            user_id=user_id,
        )
