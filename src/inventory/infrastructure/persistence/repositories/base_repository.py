"""Generic base repository implementation with SQLAlchemy.

Provides CRUD operations for any entity/model pair.
Concrete repositories extend this to add entity-specific queries.
"""

import uuid
from typing import Generic, Optional, TypeVar, TYPE_CHECKING

from sqlalchemy.orm import Session

from inventory.infrastructure.persistence.database import Base

if TYPE_CHECKING:
    from inventory.domain.entities.base_entity import BaseEntity

DomainEntity = TypeVar("DomainEntity", bound="BaseEntity")
ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[DomainEntity, ModelType]):
    """Generic SQLAlchemy repository.

    Concrete repositories inherit from this and add domain-specific methods.
    """

    def __init__(self, db: Session, model_class: type[ModelType]):
        self.db = db
        self.model_class = model_class

    def _get_by_id(self, entity_id: uuid.UUID) -> Optional[ModelType]:
        """Find a model by its ID."""
        return self.db.get(self.model_class, str(entity_id))

    def _add(self, model: ModelType) -> ModelType:
        """Persist a new model."""
        self.db.add(model)
        self.db.flush()
        self.db.refresh(model)
        return model

    def _update(self, model: ModelType) -> ModelType:
        """Update an existing model."""
        merged = self.db.merge(model)
        self.db.flush()
        return merged

    def _delete(self, model: ModelType) -> None:
        """Remove a model."""
        self.db.delete(model)
        self.db.flush()
