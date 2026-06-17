"""SQLAlchemy implementation of StockRepository port."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from inventory.domain.entities.stock_item import StockItem
from inventory.domain.ports.repositories import StockRepository
from inventory.infrastructure.persistence.models.stock_item_model import StockItemModel
from inventory.infrastructure.persistence.repositories.base_repository import BaseRepository


class SqlAlchemyStockRepository(BaseRepository[StockItem, StockItemModel], StockRepository):
    """Concrete StockRepository backed by SQLAlchemy."""

    def __init__(self, db: Session):
        super().__init__(db, StockItemModel)

    def get_by_id(self, stock_id: uuid.UUID) -> Optional[StockItem]:
        model = self._get_by_id(stock_id)
        return model.to_domain() if model else None

    def get_by_product(self, product_id: uuid.UUID) -> Optional[StockItem]:
        model = (
            self.db.query(StockItemModel)
            .filter(StockItemModel.product_id == str(product_id))
            .first()
        )
        return model.to_domain() if model else None

    def add(self, stock_item: StockItem) -> StockItem:
        model = StockItemModel.from_domain(stock_item)
        saved = self._add(model)
        return saved.to_domain()

    def update(self, stock_item: StockItem) -> StockItem:
        model = StockItemModel.from_domain(stock_item)
        updated = self._update(model)
        return updated.to_domain()

    def count_all(self) -> int:
        return self.db.query(StockItemModel).count()

    def list_all(self, skip: int = 0, limit: int = 100) -> list[StockItem]:
        models = self.db.query(StockItemModel).offset(skip).limit(limit).all()
        return [m.to_domain() for m in models]

    def list_low_stock(self) -> list[StockItem]:
        """List stock items where quantity < min_stock threshold."""
        models = (
            self.db.query(StockItemModel)
            .filter(StockItemModel.quantity < StockItemModel.min_stock)
            .all()
        )
        return [m.to_domain() for m in models]
