"""SQLAlchemy implementation of ProductRepository port."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from inventory.domain.entities.product import Product
from inventory.domain.ports.repositories import ProductRepository
from inventory.domain.value_objects.sku import SKU
from inventory.infrastructure.persistence.models.product_model import ProductModel
from inventory.infrastructure.persistence.repositories.base_repository import BaseRepository


class SqlAlchemyProductRepository(BaseRepository[Product, ProductModel], ProductRepository):
    """Concrete ProductRepository backed by SQLAlchemy."""

    def __init__(self, db: Session):
        super().__init__(db, ProductModel)

    def get_by_id(self, product_id: uuid.UUID) -> Optional[Product]:
        model = self._get_by_id(product_id)
        return model.to_domain() if model else None

    def get_by_sku(self, sku: SKU) -> Optional[Product]:
        model = self.db.query(ProductModel).filter(ProductModel.sku == str(sku)).first()
        return model.to_domain() if model else None

    def add(self, product: Product) -> Product:
        model = ProductModel.from_domain(product)
        saved = self._add(model)
        return saved.to_domain()

    def update(self, product: Product) -> Product:
        """Update an existing product."""
        model = ProductModel.from_domain(product)
        updated = self._update(model)
        return updated.to_domain()

    def delete(self, product_id: uuid.UUID) -> None:
        """Soft-delete (deactivate) the product."""
        model = self._get_by_id(product_id)
        if model is not None:
            model.is_active = False
            self._update(model)

    def _apply_filters(self, query, active_only, category_id, search):
        if active_only:
            query = query.filter(ProductModel.is_active == True)
        if category_id is not None:
            query = query.filter(ProductModel.category_id == str(category_id))
        if search:
            term = f"%{search}%"
            query = query.filter(
                (ProductModel.name.ilike(term)) | (ProductModel.sku.ilike(term))
            )
        return query

    def count_all(
        self,
        active_only: bool = True,
        category_id: Optional[uuid.UUID] = None,
        search: Optional[str] = None,
    ) -> int:
        query = self.db.query(ProductModel)
        query = self._apply_filters(query, active_only, category_id, search)
        return query.count()

    def list_all(
        self,
        active_only: bool = True,
        category_id: Optional[uuid.UUID] = None,
        search: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Product]:
        query = self.db.query(ProductModel)
        query = self._apply_filters(query, active_only, category_id, search)
        models = query.offset(skip).limit(limit).all()
        return [m.to_domain() for m in models]
