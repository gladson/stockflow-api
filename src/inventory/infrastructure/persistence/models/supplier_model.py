"""SQLAlchemy ORM model for suppliers table."""

import uuid
from datetime import datetime, timezone
from typing import Optional, TYPE_CHECKING

from sqlalchemy import String, Boolean, DateTime, Numeric, ForeignKey, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from inventory.infrastructure.persistence.database import Base

# Association table for N:N Supplier-Product relationship
supplier_products_table = Table(
    "supplier_products",
    Base.metadata,
    Column("supplier_id", String(36), ForeignKey("suppliers.id", ondelete="CASCADE"), primary_key=True),
    Column("product_id", String(36), ForeignKey("products.id", ondelete="CASCADE"), primary_key=True),
    Column("supplier_sku", String(50), nullable=True),
    Column("unit_price", Numeric(12, 2), nullable=True),
)

if TYPE_CHECKING:
    from inventory.infrastructure.persistence.models.product_model import ProductModel


class SupplierModel(Base):
    __tablename__ = "suppliers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    cnpj: Mapped[Optional[str]] = mapped_column(String(18), unique=True, nullable=True)
    email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    # N:N relationship with products
    products: Mapped[list["ProductModel"]] = relationship(
        "ProductModel", secondary=supplier_products_table, backref="suppliers"
    )

    @classmethod
    def from_domain(cls, supplier) -> "SupplierModel":
        """Convert domain Supplier entity to ORM model."""
        return cls(
            id=str(supplier.id),
            name=supplier.name,
            cnpj=str(supplier.cnpj) if supplier.cnpj else None,
            email=str(supplier.email) if supplier.email else None,
            phone=str(supplier.phone) if supplier.phone else None,
            is_active=supplier.is_active,
            created_at=supplier.created_at,
            updated_at=supplier.updated_at,
        )

    def to_domain(self) -> "Supplier":
        """Convert ORM model to domain Supplier entity."""
        import uuid as _uuid
        from inventory.domain.entities.supplier import Supplier
        from inventory.domain.value_objects.cnpj import CNPJ
        from inventory.domain.value_objects.email import Email
        from inventory.domain.value_objects.phone import Phone

        return Supplier(
            id=_uuid.UUID(self.id),
            name=self.name,
            cnpj=CNPJ(self.cnpj) if self.cnpj else None,
            email=Email(self.email) if self.email else None,
            phone=Phone(self.phone) if self.phone else None,
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at,
            supplied_product_ids=[
                _uuid.UUID(p.id) for p in (self.products or [])
            ],
        )
