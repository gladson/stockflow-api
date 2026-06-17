"""Base DTO for use case outputs."""

from dataclasses import dataclass, field


@dataclass
class BaseOutputDTO:
    """Common output fields for all use cases."""

    success: bool = True
    errors: list[str] = field(default_factory=list)

    def add_error(self, message: str) -> None:
        """Record an error and mark as failed."""
        self.success = False
        self.errors.append(message)
