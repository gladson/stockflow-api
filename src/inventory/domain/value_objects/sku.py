"""SKU (Stock Keeping Unit) value object."""

import re
from dataclasses import dataclass

from inventory.domain.exceptions.domain_exceptions import ValidationException


# SKU format: uppercase alphanumeric + dashes, 3 to 30 chars
_SKU_PATTERN = re.compile(r"^[A-Z0-9][A-Z0-9-]{1,28}[A-Z0-9]$")


@dataclass(frozen=True)
class SKU:
    """Immutable SKU with format validation.

    Valid format: uppercase alphanumeric with optional dashes, 3-30 chars.
    Examples: "PROD-001", "SKU123", "ELET-CAT-001"
    """

    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise ValidationException("SKU cannot be empty.")
        if not _SKU_PATTERN.match(self.value):
            raise ValidationException(
                f"Invalid SKU format: '{self.value}'. "
                "Must be 3-30 uppercase alphanumeric characters with optional dashes."
            )

    def __str__(self) -> str:
        return self.value
