"""External service interfaces (ports).

These define contracts for services that the domain depends on,
like notifications, reporting, or third-party integrations.
"""

from abc import ABC, abstractmethod


class NotificationService(ABC):
    """Port for sending notifications (email, webhook, push)."""

    @abstractmethod
    def send_low_stock_alert(
        self,
        product_name: str,
        current_quantity: float,
        min_stock: float,
        recipients: list[str],
    ) -> None:
        """Send an alert when a product is below minimum stock."""
        ...


class ReportService(ABC):
    """Port for generating inventory reports."""

    @abstractmethod
    def generate_stock_report(self, filters: dict) -> str:
        """Generate a stock report (returns file path or URL)."""
        ...
