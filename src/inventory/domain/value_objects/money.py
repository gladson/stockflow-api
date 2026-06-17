"""Money value object — immutable amount with currency."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Self

from inventory.domain.exceptions.domain_exceptions import ValidationException


@dataclass(frozen=True)
class Money:
    """Immutable monetary value with amount and currency.

    Supports arithmetic operations and comparison.
    Default currency is BRL (Brazilian Real).
    """

    amount: Decimal
    currency: str = "BRL"

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValidationException("Money amount cannot be negative.")
        if not self.currency.strip():
            raise ValidationException("Currency cannot be empty.")

    @classmethod
    def zero(cls, currency: str = "BRL") -> "Money":
        """Factory for zero-amount money."""
        return cls(amount=Decimal("0"), currency=currency)

    @classmethod
    def from_str(cls, value: str, currency: str = "BRL") -> "Money":
        """Factory from string amount."""
        try:
            amount = Decimal(value)
        except InvalidOperation:
            raise ValidationException(f"Invalid money amount: '{value}'.")
        return cls(amount=amount, currency=currency)

    def __add__(self, other: "Money") -> "Money":
        self._check_currency(other)
        return Money(amount=self.amount + other.amount, currency=self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._check_currency(other)
        result = self.amount - other.amount
        if result < 0:
            raise ValidationException("Money subtraction would result in negative amount.")
        return Money(amount=result, currency=self.currency)

    def __mul__(self, factor: int | float | Decimal) -> "Money":
        if isinstance(factor, float):
            factor = Decimal(str(factor))
        return Money(amount=self.amount * factor, currency=self.currency)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Money):
            return False
        return self.amount == other.amount and self.currency == other.currency

    def __lt__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount < other.amount

    def __le__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount <= other.amount

    def __gt__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount > other.amount

    def __ge__(self, other: "Money") -> bool:
        self._check_currency(other)
        return self.amount >= other.amount

    def _check_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValidationException(
                f"Cannot operate on different currencies: {self.currency} vs {other.currency}."
            )

    def __str__(self) -> str:
        return f"{self.currency} {self.amount:,.2f}"
