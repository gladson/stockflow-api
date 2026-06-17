"""Dependency Injection container — wires concrete implementations to ports.

In a production system, consider using a DI framework like `dependency-injector`.
This manual container is sufficient for the current scale and keeps dependencies explicit.
"""

from sqlalchemy.orm import Session

from inventory.infrastructure.persistence.database import SessionLocal
from inventory.infrastructure.persistence.unit_of_work import SqlAlchemyUnitOfWork
from inventory.infrastructure.persistence.repositories.product_repository import SqlAlchemyProductRepository
from inventory.infrastructure.persistence.repositories.category_repository import SqlAlchemyCategoryRepository
from inventory.infrastructure.persistence.repositories.stock_repository import SqlAlchemyStockRepository
from inventory.infrastructure.persistence.repositories.stock_movement_repository import SqlAlchemyStockMovementRepository
from inventory.infrastructure.persistence.repositories.supplier_repository import SqlAlchemySupplierRepository
from inventory.infrastructure.persistence.repositories.user_repository import SqlAlchemyUserRepository


class Container:
    """Simple DI container that creates repositories and other dependencies.

    Repositories are created per-session (request-scoped).
    Use `container.new_scope(db_session)` to get a scoped version for each request.
    """

    def __init__(self, db: Session | None = None):
        self._db = db

    @property
    def db(self) -> Session:
        if self._db is None:
            self._db = SessionLocal()
        return self._db

    @property
    def uow(self) -> SqlAlchemyUnitOfWork:
        uow = SqlAlchemyUnitOfWork(SessionLocal)
        uow.set_session(self.db)
        return uow

    @property
    def products(self) -> SqlAlchemyProductRepository:
        return SqlAlchemyProductRepository(self.db)

    @property
    def categories(self) -> SqlAlchemyCategoryRepository:
        return SqlAlchemyCategoryRepository(self.db)

    @property
    def stock(self) -> SqlAlchemyStockRepository:
        return SqlAlchemyStockRepository(self.db)

    @property
    def stock_movements(self) -> SqlAlchemyStockMovementRepository:
        return SqlAlchemyStockMovementRepository(self.db)

    @property
    def suppliers(self) -> SqlAlchemySupplierRepository:
        return SqlAlchemySupplierRepository(self.db)

    @property
    def users(self) -> SqlAlchemyUserRepository:
        return SqlAlchemyUserRepository(self.db)

    def close(self) -> None:
        if self._db is not None:
            self._db.close()
            self._db = None
