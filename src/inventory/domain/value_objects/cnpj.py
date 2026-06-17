"""CNPJ value object with validation (Brazilian company registry)."""

import re
from dataclasses import dataclass

from inventory.domain.exceptions.domain_exceptions import ValidationException


def _validate_cnpj_digits(cnpj: str) -> bool:
    """Validate CNPJ check digits."""
    cnpj_clean = re.sub(r"\D", "", cnpj)

    if len(cnpj_clean) != 14:
        return False

    if cnpj_clean == cnpj_clean[0] * 14:
        return False

    # First check digit
    weights = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    total = sum(int(d) * w for d, w in zip(cnpj_clean[:12], weights))
    remainder = total % 11
    digit1 = 0 if remainder < 2 else 11 - remainder
    if int(cnpj_clean[12]) != digit1:
        return False

    # Second check digit
    weights = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    total = sum(int(d) * w for d, w in zip(cnpj_clean[:13], weights))
    remainder = total % 11
    digit2 = 0 if remainder < 2 else 11 - remainder
    if int(cnpj_clean[13]) != digit2:
        return False

    return True


@dataclass(frozen=True)
class CNPJ:
    """Immutable CNPJ with check-digit validation.

    Accepts raw digits (14 chars) or formatted (XX.XXX.XXX/XXXX-XX).
    """

    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise ValidationException("CNPJ cannot be empty.")
        if not _validate_cnpj_digits(self.value):
            raise ValidationException(f"Invalid CNPJ: '{self.value}'.")

    @property
    def raw(self) -> str:
        """Return only digits."""
        return re.sub(r"\D", "", self.value)

    @property
    def formatted(self) -> str:
        """Return formatted XX.XXX.XXX/XXXX-XX."""
        d = self.raw
        return f"{d[:2]}.{d[2:5]}.{d[5:8]}/{d[8:12]}-{d[12:14]}"

    def __str__(self) -> str:
        return self.formatted
