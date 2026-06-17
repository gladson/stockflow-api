"""ORM models — import all so Alembic autogenerate can discover them."""

from inventory.infrastructure.persistence.models import (  # noqa: F401
    product_model,
    category_model,
    stock_item_model,
    stock_movement_model,
    supplier_model,
    user_model,
)
