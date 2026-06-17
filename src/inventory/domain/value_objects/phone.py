"""Phone value object with Brazilian phone formatting."""

import re
from dataclasses import dataclass

from inventory.domain.exceptions.domain_exceptions import ValidationException


@dataclass(frozen=True)
class Phone:
    """Immutable phone number — stores digits only, formats on display."""

    value: str

    def __post_init__(self) -> None:
        cleaned = re.sub(r"\D", "", self.value)
        if len(cleaned) < 10 or len(cleaned) > 11:
            raise ValidationException(f"Invalid phone number: '{self.value}'. Must have 10-11 digits.")
        # Bypass frozen to store cleaned value
        object.__setattr__(self, "value", cleaned)

    @property
    def formatted(self) -> str:
        """Format as (XX) XXXXX-XXXX or (XX) XXXX-XXXX."""
        if len(self.value) == 11:
            return f"({self.value[:2]}) {self.value[2:7]}-{self.value[7:]}"
        return f"({self.value[:2]}) {self.value[2:6]}-{self.value[6:]}"

    def __str__(self) -> str:
        return self.formatted
