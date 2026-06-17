"""User role enum for authorization."""

from enum import StrEnum


class UserRole(StrEnum):
    """Roles with increasing permission levels."""

    VIEWER = "VIEWER"        # Read-only
    OPERATOR = "OPERATOR"    # Stock movements
    MANAGER = "MANAGER"      # Product/category management + stock
    ADMIN = "ADMIN"          # Full access
