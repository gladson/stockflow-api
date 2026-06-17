"""SQLAlchemy Unit of Work — concrete transaction boundary."""

from sqlalchemy.orm import Session


class SqlAlchemyUnitOfWork:
    """Manages a SQLAlchemy session as a transaction boundary.

    Implements the AbstractUnitOfWork port. Usage:

        uow = SqlAlchemyUnitOfWork(session_factory)
        with uow:
            uow.products.add(product)
            uow.commit()
    """

    def __init__(self, session_factory):
        self.session_factory = session_factory
        self._session: Session | None = None
        self._owns_session: bool = False

    @property
    def session(self) -> Session:
        if self._session is None:
            self._session = self.session_factory()
            self._owns_session = True
        return self._session

    def set_session(self, session: Session) -> None:
        """Inject an externally-managed session (e.g., from FastAPI dependency)."""
        self._session = session
        self._owns_session = False

    def commit(self) -> None:
        if self._session is not None:
            self._session.commit()

    def rollback(self) -> None:
        if self._session is not None:
            self._session.rollback()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            self.rollback()
        if self._owns_session and self._session is not None:
            self._session.close()
        return None
