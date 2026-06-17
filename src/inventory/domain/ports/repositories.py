"""Repository interfaces (ports) for the domain layer.

Each repository is a small, segregated interface following ISP (Interface Segregation).
The domain layer depends on these abstractions, never on concrete implementations.
"""

import uuid
from abc import ABC, abstractmethod
from typing import Optional

from inventory.domain.entities.product import Product
from inventory.domain.entities.category import Category
from inventory.domain.entities.stock_item import StockItem
from inventory.domain.entities.stock_movement import StockMovement
from inventory.domain.entities.supplier import Supplier
from inventory.domain.entities.user import User
from inventory.domain.value_objects.sku import SKU


# --- Product ---

class ProductRepository(ABC):
    """Repository for Product aggregate."""

    @abstractmethod
    def get_by_id(self, product_id: uuid.UUID) -> Optional[Product]:
        """Find a product by its ID."""
        ...

    @abstractmethod
    def get_by_sku(self, sku: SKU) -> Optional[Product]:
        """Find a product by its SKU."""
        ...

    @abstractmethod
    def add(self, product: Product) -> Product:
        """Persist a new product."""
        ...

    @abstractmethod
    def update(self, product: Product) -> Product:
        """Update an existing product."""
        ...

    @abstractmethod
    def delete(self, product_id: uuid.UUID) -> None:
        """Soft-delete (deactivate) a product."""
        ...

    @abstractmethod
    def count_all(
        self,
        active_only: bool = True,
        category_id: Optional[uuid.UUID] = None,
        search: Optional[str] = None,
    ) -> int:
        """Count products matching the given filters."""
        ...

    @abstractmethod
    def list_all(
        self,
        active_only: bool = True,
        category_id: Optional[uuid.UUID] = None,
        search: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Product]:
        """List products with optional filters."""
        ...


# --- Category ---

class CategoryRepository(ABC):
    """Repository for Category aggregate."""

    @abstractmethod
    def get_by_id(self, category_id: uuid.UUID) -> Optional[Category]:
        """Find a category by its ID."""
        ...

    @abstractmethod
    def add(self, category: Category) -> Category:
        """Persist a new category."""
        ...

    @abstractmethod
    def update(self, category: Category) -> Category:
        """Update an existing category."""
        ...

    @abstractmethod
    def delete(self, category_id: uuid.UUID) -> None:
        """Remove a category (only if it has no products)."""
        ...

    @abstractmethod
    def count_all(self, active_only: bool = True) -> int:
        """Count categories matching filters."""
        ...

    @abstractmethod
    def list_all(self, active_only: bool = True) -> list[Category]:
        """List all categories (flat)."""
        ...

    @abstractmethod
    def get_tree(self) -> list[Category]:
        """Get categories as a hierarchical tree."""
        ...

    @abstractmethod
    def get_children(self, parent_id: uuid.UUID) -> list[Category]:
        """Get direct children of a category."""
        ...


# --- StockItem ---

class StockRepository(ABC):
    """Repository for StockItem aggregate."""

    @abstractmethod
    def get_by_id(self, stock_id: uuid.UUID) -> Optional[StockItem]:
        """Find a stock item by its ID."""
        ...

    @abstractmethod
    def get_by_product(self, product_id: uuid.UUID) -> Optional[StockItem]:
        """Find the stock item for a given product."""
        ...

    @abstractmethod
    def add(self, stock_item: StockItem) -> StockItem:
        """Persist a new stock item."""
        ...

    @abstractmethod
    def update(self, stock_item: StockItem) -> StockItem:
        """Update an existing stock item."""
        ...

    @abstractmethod
    def count_all(self) -> int:
        """Count all stock items."""
        ...

    @abstractmethod
    def list_all(self, skip: int = 0, limit: int = 100) -> list[StockItem]:
        """List all stock items."""
        ...

    @abstractmethod
    def list_low_stock(self) -> list[StockItem]:
        """List stock items below their minimum threshold."""
        ...


# --- StockMovement ---

class StockMovementRepository(ABC):
    """Repository for StockMovement (audit log)."""

    @abstractmethod
    def add(self, movement: StockMovement) -> StockMovement:
        """Record a new stock movement."""
        ...

    @abstractmethod
    def get_by_id(self, movement_id: uuid.UUID) -> Optional[StockMovement]:
        """Find a movement by its ID."""
        ...

    @abstractmethod
    def count_by_product(self, product_id: uuid.UUID) -> int:
        """Count movements for a specific product."""
        ...

    @abstractmethod
    def count_all(self) -> int:
        """Count all movements."""
        ...

    @abstractmethod
    def list_by_product(
        self,
        product_id: uuid.UUID,
        skip: int = 0,
        limit: int = 100,
    ) -> list[StockMovement]:
        """List movements for a specific product."""
        ...

    @abstractmethod
    def list_all(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> list[StockMovement]:
        """List all movements."""
        ...


# --- Supplier ---

class SupplierRepository(ABC):
    """Repository for Supplier aggregate."""

    @abstractmethod
    def get_by_id(self, supplier_id: uuid.UUID) -> Optional[Supplier]:
        """Find a supplier by its ID."""
        ...

    @abstractmethod
    def add(self, supplier: Supplier) -> Supplier:
        """Persist a new supplier."""
        ...

    @abstractmethod
    def update(self, supplier: Supplier) -> Supplier:
        """Update an existing supplier."""
        ...

    @abstractmethod
    def count_all(self, active_only: bool = True) -> int:
        """Count suppliers matching filters."""
        ...

    @abstractmethod
    def list_all(self, active_only: bool = True) -> list[Supplier]:
        """List all suppliers."""
        ...

    @abstractmethod
    def get_by_product(self, product_id: uuid.UUID) -> list[Supplier]:
        """List suppliers for a given product."""
        ...


# --- User ---

class UserRepository(ABC):
    """Repository for User aggregate."""

    @abstractmethod
    def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        """Find a user by ID."""
        ...

    @abstractmethod
    def get_by_email(self, email: str) -> Optional[User]:
        """Find a user by email."""
        ...

    @abstractmethod
    def add(self, user: User) -> User:
        """Persist a new user."""
        ...

    @abstractmethod
    def update(self, user: User) -> User:
        """Update an existing user."""
        ...
