"""Base use case with generic input/output DTO typing."""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

InputDTO = TypeVar("InputDTO")
OutputDTO = TypeVar("OutputDTO")


class AbstractUseCase(ABC, Generic[InputDTO, OutputDTO]):
    """Abstract base for all use cases.

    Each use case implements a single operation (SRP).
    Dependencies are injected via the constructor (DIP).
    """

    @abstractmethod
    def execute(self, input_dto: InputDTO) -> OutputDTO:
        """Execute the use case with the given input."""
        ...
