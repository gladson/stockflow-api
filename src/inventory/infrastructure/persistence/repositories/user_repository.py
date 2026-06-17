"""SQLAlchemy implementation of UserRepository port."""

import uuid
from typing import Optional

from sqlalchemy.orm import Session

from inventory.domain.entities.user import User
from inventory.domain.ports.repositories import UserRepository
from inventory.infrastructure.persistence.models.user_model import UserModel
from inventory.infrastructure.persistence.repositories.base_repository import BaseRepository


class SqlAlchemyUserRepository(BaseRepository[User, UserModel], UserRepository):
    """Concrete UserRepository backed by SQLAlchemy."""

    def __init__(self, db: Session):
        super().__init__(db, UserModel)

    def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        model = self._get_by_id(user_id)
        return model.to_domain() if model else None

    def get_by_email(self, email: str) -> Optional[User]:
        model = self.db.query(UserModel).filter(UserModel.email == email).first()
        return model.to_domain() if model else None

    def add(self, user: User) -> User:
        model = UserModel.from_domain(user)
        saved = self._add(model)
        return saved.to_domain()

    def update(self, user: User) -> User:
        model = UserModel.from_domain(user)
        updated = self._update(model)
        return updated.to_domain()
