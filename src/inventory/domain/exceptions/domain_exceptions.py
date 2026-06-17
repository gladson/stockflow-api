"""Base domain exceptions."""


class DomainException(Exception):
    """Base exception for all domain errors."""

    def __init__(self, message: str = "A domain error occurred."):
        self.message = message
        super().__init__(self.message)


class NotFoundException(DomainException):
    """Entity not found."""

    def __init__(self, entity_name: str, entity_id: str):
        self.entity_name = entity_name
        self.entity_id = entity_id
        super().__init__(f"{entity_name} with id '{entity_id}' not found.")


class ValidationException(DomainException):
    """Domain validation error."""

    def __init__(self, message: str):
        super().__init__(message)
