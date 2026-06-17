"""SQLAlchemy implementation of StockMovementRepository port."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from inventory.domain.entities.stock_movement import StockMovement
from inventory.domain.ports.repositories import StockMovementRepository
from inventory.infrastructure.persistence.models.stock_movement_model import StockMovementModel
from inventory.infrastructure.persistence.repositories.base_repository import BaseRepository


class SqlAlchemyStockMovementRepository(BaseRepository[StockMovement, StockMovementModel], StockMovementRepository):
    """Concrete StockMovementRepository backed by SQLAlchemy."""

    def __init__(self, db: Session):
        super().__init__(db, StockMovementModel)

    def add(self, movement: StockMovement) -> StockMovement:
        model = StockMovementModel.from_domain(movement)
        saved = self._add(model)
        return saved.to_domain()

    def get_by_id(self, movement_id: uuid.UUID) -> Optional[StockMovement]:
        model = self._get_by_id(movement_id)
        return model.to_domain() if model else None

    def count_by_product(self, product_id: uuid.UUID) -> int:
        return (
            self.db.query(StockMovementModel)
            .filter(StockMovementModel.product_id == str(product_id))
            .count()
        )

    def count_all(self) -> int:
        return self.db.query(StockMovementModel).count()

    def list_by_product(
        self,
        product_id: uuid.UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> list[StockMovement]:
        models = (
            self.db.query(StockMovementModel)
            .filter(StockMovementModel.product_id == str(product_id))
            .order_by(StockMovementModel.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [m.to_domain() for m in models]

    def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[StockMovement]:
        models = (
            self.db.query(StockMovementModel)
            .order_by(StockMovementModel.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [m.to_domain() for m in models]
