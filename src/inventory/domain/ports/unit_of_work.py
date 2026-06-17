"""Unit of Work pattern — transaction boundary.

Abstracts away the transaction management from the application layer.
The concrete implementation (SqlAlchemyUnitOfWork) lives in infrastructure.
"""

from abc import ABC, abstractmethod
from typing import Self


class AbstractUnitOfWork(ABC):
    """Abstract transaction boundary.

    Usage:
        async with uow:
            repo.add(entity)
            uow.commit()
    """

    @abstractmethod
    def commit(self) -> None:
        """Commit the current transaction."""
        ...

    @abstractmethod
    def rollback(self) -> None:
        """Rollback the current transaction."""
        ...

    @abstractmethod
    def __enter__(self) -> Self:
        ...

    @abstractmethod
    def __exit__(self, exc_type, exc_val, exc_tb) -> bool | None:
        ...
