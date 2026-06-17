"""Base entity for all domain entities.

Provides identity, timestamps, and comparison by identity (not attributes).
"""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(kw_only=True, eq=False)
class BaseEntity:
    """Base class for all domain entities.

    Identity is defined by `id` (UUID), not by attribute values.
    Two entities are equal if they share the same identity.
    """

    id: uuid.UUID = field(default_factory=uuid.uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, BaseEntity):
            return False
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)

    def touch(self) -> None:
        """Update the `updated_at` timestamp to now."""
        self.updated_at = datetime.now(timezone.utc)
