"""DTOs for supplier use cases."""

import uuid
from dataclasses import dataclass, field

from inventory.application.dto.base_dto import BaseOutputDTO


@dataclass
class SupplierOutputDTO(BaseOutputDTO):
    """Supplier data returned to callers."""
    id: uuid.UUID | None = None
    name: str = ""
    cnpj: str | None = None
    email: str | None = None
    phone: str | None = None
    is_active: bool = True
    supplied_product_ids: list[uuid.UUID] = field(default_factory=list)


@dataclass
class CreateSupplierInputDTO:
    """Input for creating a supplier."""
    name: str
    cnpj: str | None = None
    email: str | None = None
    phone: str | None = None


@dataclass
class ListSuppliersOutputDTO(BaseOutputDTO):
    """Supplier list result."""
    suppliers: list[SupplierOutputDTO] = field(default_factory=list)


@dataclass
class LinkSupplierProductInputDTO:
    """Input for linking/unlinking a product to a supplier."""
    supplier_id: uuid.UUID
    product_id: uuid.UUID
