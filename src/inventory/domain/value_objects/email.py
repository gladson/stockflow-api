"""Email value object with validation."""

import re
from dataclasses import dataclass

from inventory.domain.exceptions.domain_exceptions import ValidationException


_EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


@dataclass(frozen=True)
class Email:
    """Immutable email address with format validation."""

    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise ValidationException("Email cannot be empty.")
        if not _EMAIL_PATTERN.match(self.value):
            raise ValidationException(f"Invalid email format: '{self.value}'.")

    def __str__(self) -> str:
        return self.value
