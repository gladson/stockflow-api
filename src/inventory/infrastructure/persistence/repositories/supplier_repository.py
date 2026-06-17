"""SQLAlchemy implementation of SupplierRepository port."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from inventory.domain.entities.supplier import Supplier
from inventory.domain.ports.repositories import SupplierRepository
from inventory.infrastructure.persistence.models.supplier_model import SupplierModel
from inventory.infrastructure.persistence.models.product_model import ProductModel
from inventory.infrastructure.persistence.repositories.base_repository import BaseRepository


class SqlAlchemySupplierRepository(BaseRepository[Supplier, SupplierModel], SupplierRepository):
    """Concrete SupplierRepository backed by SQLAlchemy."""

    def __init__(self, db: Session):
        super().__init__(db, SupplierModel)

    def get_by_id(self, supplier_id: uuid.UUID) -> Optional[Supplier]:
        model = self._get_by_id(supplier_id)
        return model.to_domain() if model else None

    def add(self, supplier: Supplier) -> Supplier:
        model = SupplierModel.from_domain(supplier)
        # Handle product linking (stored in domain for initial creation)
        if supplier.supplied_product_ids:
            products = (
                self.db.query(ProductModel)
                .filter(ProductModel.id.in_([str(pid) for pid in supplier.supplied_product_ids]))
                .all()
            )
            model.products = products
        saved = self._add(model)
        return saved.to_domain()

    def update(self, supplier: Supplier) -> Supplier:
        model = self._get_by_id(supplier.id)
        if model is None:
            raise ValueError(f"Supplier {supplier.id} not found")
        model.name = supplier.name
        model.cnpj = str(supplier.cnpj) if supplier.cnpj else None
        model.email = str(supplier.email) if supplier.email else None
        model.phone = str(supplier.phone) if supplier.phone else None
        model.is_active = supplier.is_active
        # Sync product links
        if supplier.supplied_product_ids:
            products = (
                self.db.query(ProductModel)
                .filter(ProductModel.id.in_([str(pid) for pid in supplier.supplied_product_ids]))
                .all()
            )
            model.products = products
        updated = self._update(model)
        return updated.to_domain()

    def count_all(self, active_only: bool = True) -> int:
        query = self.db.query(SupplierModel)
        if active_only:
            query = query.filter(SupplierModel.is_active == True)
        return query.count()

    def list_all(self, active_only: bool = True) -> list[Supplier]:
        query = self.db.query(SupplierModel)
        if active_only:
            query = query.filter(SupplierModel.is_active == True)
        models = query.order_by(SupplierModel.name).all()
        return [m.to_domain() for m in models]

    def get_by_product(self, product_id: uuid.UUID) -> list[Supplier]:
        models = (
            self.db.query(SupplierModel)
            .join(SupplierModel.products)
            .filter(ProductModel.id == str(product_id))
            .all()
        )
        return [m.to_domain() for m in models]
