"""SQLAlchemy ORM model for users table."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import String, Boolean, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from inventory.infrastructure.persistence.database import Base


class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False, default="VIEWER")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc)
    )

    @classmethod
    def from_domain(cls, user) -> "UserModel":
        """Convert domain User entity to ORM model."""
        return cls(
            id=str(user.id),
            name=user.name,
            email=str(user.email),
            password_hash=user.password_hash,
            role=user.role.value,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at,
        )

    def to_domain(self) -> "User":
        """Convert ORM model to domain User entity."""
        import uuid as _uuid
        from inventory.domain.entities.user import User
        from inventory.domain.enums.user_role import UserRole
        from inventory.domain.value_objects.email import Email

        return User(
            id=_uuid.UUID(self.id),
            name=self.name,
            email=Email(self.email),
            password_hash=self.password_hash,
            role=UserRole(self.role),
            is_active=self.is_active,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )
