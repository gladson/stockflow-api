"""Address value object."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Address:
    """Immutable Brazilian address."""

    street: str
    number: str
    neighborhood: str
    city: str
    state: str
    zip_code: str
    complement: str = ""

    @property
    def full(self) -> str:
        """Full address as a single string."""
        base = f"{self.street}, {self.number}"
        if self.complement:
            base += f" - {self.complement}"
        return f"{base}, {self.neighborhood}, {self.city}/{self.state} - CEP {self.zip_code}"

    def __str__(self) -> str:
        return self.full
