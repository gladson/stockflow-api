"""FastAPI dependency injection — provides database sessions and use cases."""

from fastapi import Depends
from sqlalchemy.orm import Session

from inventory.infrastructure.persistence.database import SessionLocal
from inventory.di.container import Container


def get_db():
    """Yield a SQLAlchemy session (FastAPI dependency)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_product_repo(db: Session = Depends(get_db)):
    """Provide SqlAlchemyProductRepository."""
    from inventory.infrastructure.persistence.repositories.product_repository import SqlAlchemyProductRepository
    return SqlAlchemyProductRepository(db)


def get_category_repo(db: Session = Depends(get_db)):
    """Provide SqlAlchemyCategoryRepository."""
    from inventory.infrastructure.persistence.repositories.category_repository import SqlAlchemyCategoryRepository
    return SqlAlchemyCategoryRepository(db)


def get_stock_repo(db: Session = Depends(get_db)):
    """Provide SqlAlchemyStockRepository."""
    from inventory.infrastructure.persistence.repositories.stock_repository import SqlAlchemyStockRepository
    return SqlAlchemyStockRepository(db)


def get_movement_repo(db: Session = Depends(get_db)):
    """Provide SqlAlchemyStockMovementRepository."""
    from inventory.infrastructure.persistence.repositories.stock_movement_repository import SqlAlchemyStockMovementRepository
    return SqlAlchemyStockMovementRepository(db)


def get_supplier_repo(db: Session = Depends(get_db)):
    """Provide SqlAlchemySupplierRepository."""
    from inventory.infrastructure.persistence.repositories.supplier_repository import SqlAlchemySupplierRepository
    return SqlAlchemySupplierRepository(db)


def get_uow(db: Session = Depends(get_db)):
    """Provide SqlAlchemyUnitOfWork with injected session."""
    from inventory.infrastructure.persistence.unit_of_work import SqlAlchemyUnitOfWork
    uow = SqlAlchemyUnitOfWork(SessionLocal)
    uow.set_session(db)
    return uow
