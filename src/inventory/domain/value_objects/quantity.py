"""Quantity value object — amount with unit of measure."""

from dataclasses import dataclass
from decimal import Decimal

from inventory.domain.enums.unit_of_measure import UnitOfMeasure
from inventory.domain.exceptions.domain_exceptions import ValidationException


@dataclass(frozen=True)
class Quantity:
    """Immutable quantity with unit of measure.

    Uses Decimal for precise arithmetic.
    """

    amount: Decimal
    unit: UnitOfMeasure

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValidationException("Quantity amount cannot be negative.")

    @classmethod
    def zero(cls, unit: UnitOfMeasure = UnitOfMeasure.UN) -> "Quantity":
        """Factory for zero quantity."""
        return cls(amount=Decimal("0"), unit=unit)

    def __add__(self, other: "Quantity") -> "Quantity":
        self._check_same_unit(other)
        return Quantity(amount=self.amount + other.amount, unit=self.unit)

    def __sub__(self, other: "Quantity") -> "Quantity":
        self._check_same_unit(other)
        result = self.amount - other.amount
        if result < 0:
            raise ValidationException("Quantity subtraction would result in negative amount.")
        return Quantity(amount=result, unit=self.unit)

    def __gt__(self, other: "Quantity") -> bool:
        self._check_same_unit(other)
        return self.amount > other.amount

    def __lt__(self, other: "Quantity") -> bool:
        self._check_same_unit(other)
        return self.amount < other.amount

    def __ge__(self, other: "Quantity") -> bool:
        self._check_same_unit(other)
        return self.amount >= other.amount

    def __le__(self, other: "Quantity") -> bool:
        self._check_same_unit(other)
        return self.amount <= other.amount

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Quantity):
            return False
        return self.amount == other.amount and self.unit == other.unit

    def _check_same_unit(self, other: "Quantity") -> None:
        if self.unit != other.unit:
            raise ValidationException(
                f"Cannot operate on different units: {self.unit} vs {other.unit}."
            )

    def to_str(self) -> str:
        return f"{self.amount} {self.unit.value}"
