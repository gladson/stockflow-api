"""Stock-specific domain exceptions."""

from inventory.domain.exceptions.domain_exceptions import DomainException


class InsufficientStockException(DomainException):
    """Raised when there is not enough stock to fulfill a request."""

    def __init__(self, product_name: str, requested: float, available: float):
        self.product_name = product_name
        self.requested = requested
        self.available = available
        super().__init__(
            f"Insufficient stock for '{product_name}': "
            f"requested {requested}, available {available}."
        )


class ProductInactiveException(DomainException):
    """Raised when an operation is attempted on an inactive product."""

    def __init__(self, product_name: str):
        self.product_name = product_name
        super().__init__(f"Product '{product_name}' is inactive.")


class StockMovementAlreadyRecordedException(DomainException):
    """Raised when trying to modify an already-recorded stock movement."""

    def __init__(self, movement_id: str):
        self.movement_id = movement_id
        super().__init__(f"Stock movement '{movement_id}' is immutable and already recorded.")
