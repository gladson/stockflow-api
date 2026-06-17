"""Domain events for stock operations.

Domain events represent something that happened in the domain.
They can be used for event-driven communication between bounded contexts.
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class StockEvent:
    """Base class for all stock-related domain events."""
    event_id: uuid.UUID = field(default_factory=uuid.uuid4)
    occurred_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True)
class StockLowEvent(StockEvent):
    """Fired when a product falls below its minimum stock threshold."""
    product_id: uuid.UUID = field(default_factory=uuid.uuid4)
    product_name: str = ""
    current_quantity: float = 0.0
    min_stock: float = 0.0


@dataclass(frozen=True)
class StockMovementRecorded(StockEvent):
    """Fired after a stock movement is successfully recorded."""
    movement_id: uuid.UUID = field(default_factory=uuid.uuid4)
    product_id: uuid.UUID = field(default_factory=uuid.uuid4)
    movement_type: str = ""
    quantity: float = 0.0
