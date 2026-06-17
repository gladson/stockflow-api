"""User domain entity."""

from dataclasses import dataclass

from inventory.domain.entities.base_entity import BaseEntity
from inventory.domain.enums.user_role import UserRole
from inventory.domain.value_objects.email import Email
from inventory.domain.exceptions.domain_exceptions import ValidationException


# Permission hierarchy: higher roles include all lower-role permissions
_ROLE_LEVEL = {
    UserRole.VIEWER: 0,
    UserRole.OPERATOR: 1,
    UserRole.MANAGER: 2,
    UserRole.ADMIN: 3,
}


@dataclass(kw_only=True, eq=False)
class User(BaseEntity):
    """System user with role-based permissions.

    Password is stored as a hash — never in plain text.
    """

    name: str
    email: Email
    password_hash: str
    role: UserRole = UserRole.VIEWER
    is_active: bool = True

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValidationException("User name cannot be empty.")
        if not self.password_hash:
            raise ValidationException("Password hash cannot be empty.")

    def has_permission(self, required_role: UserRole) -> bool:
        """Check if user has at least the required role level."""
        return _ROLE_LEVEL[self.role] >= _ROLE_LEVEL[required_role]

    def can_manage_products(self) -> bool:
        """Check if user can manage products."""
        return self.has_permission(UserRole.MANAGER)

    def can_manage_stock(self) -> bool:
        """Check if user can perform stock movements."""
        return self.has_permission(UserRole.OPERATOR)

    def is_admin(self) -> bool:
        """Check if user is an admin."""
        return self.role == UserRole.ADMIN

    def promote(self, new_role: UserRole) -> None:
        """Promote user to a higher role."""
        if _ROLE_LEVEL[new_role] <= _ROLE_LEVEL[self.role]:
            raise ValidationException("Cannot promote to same or lower role.")
        self.role = new_role
        self.touch()

    def activate(self) -> None:
        """Activate the user."""
        self.is_active = True
        self.touch()

    def deactivate(self) -> None:
        """Deactivate the user."""
        self.is_active = False
        self.touch()
