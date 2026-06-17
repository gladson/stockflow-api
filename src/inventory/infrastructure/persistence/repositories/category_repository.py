"""SQLAlchemy implementation of CategoryRepository port."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from inventory.domain.entities.category import Category
from inventory.domain.ports.repositories import CategoryRepository
from inventory.infrastructure.persistence.models.category_model import CategoryModel
from inventory.infrastructure.persistence.models.product_model import ProductModel
from inventory.infrastructure.persistence.repositories.base_repository import BaseRepository


class SqlAlchemyCategoryRepository(BaseRepository[Category, CategoryModel], CategoryRepository):
    """Concrete CategoryRepository backed by SQLAlchemy."""

    def __init__(self, db: Session):
        super().__init__(db, CategoryModel)

    def get_by_id(self, category_id: uuid.UUID) -> Optional[Category]:
        model = self._get_by_id(category_id)
        return model.to_domain() if model else None

    def add(self, category: Category) -> Category:
        model = CategoryModel.from_domain(category)
        saved = self._add(model)
        return saved.to_domain()

    def update(self, category: Category) -> Category:
        model = CategoryModel.from_domain(category)
        updated = self._update(model)
        return updated.to_domain()

    def delete(self, category_id: uuid.UUID) -> None:
        """Remove only if no products are linked."""
        model = self._get_by_id(category_id)
        if model is None:
            return
        product_count = (
            self.db.query(ProductModel)
            .filter(ProductModel.category_id == str(category_id))
            .count()
        )
        if product_count > 0:
            raise ValueError(
                f"Cannot delete category '{model.name}': {product_count} product(s) still linked."
            )
        self._delete(model)

    def count_all(self, active_only: bool = True) -> int:
        query = self.db.query(CategoryModel)
        if active_only:
            query = query.filter(CategoryModel.is_active == True)
        return query.count()

    def list_all(self, active_only: bool = True) -> list[Category]:
        query = self.db.query(CategoryModel)
        if active_only:
            query = query.filter(CategoryModel.is_active == True)
        models = query.order_by(CategoryModel.name).all()
        return [m.to_domain() for m in models]

    def get_tree(self) -> list[Category]:
        """Get only root categories with children populated."""
        root_models = (
            self.db.query(CategoryModel)
            .filter(CategoryModel.parent_id == None)
            .order_by(CategoryModel.name)
            .all()
        )
        return [m.to_domain() for m in root_models]

    def get_children(self, parent_id: uuid.UUID) -> list[Category]:
        models = (
            self.db.query(CategoryModel)
            .filter(CategoryModel.parent_id == str(parent_id))
            .order_by(CategoryModel.name)
            .all()
        )
        return [m.to_domain() for m in models]
