"""Unit tests for Product domain entity."""

import uuid
from decimal import Decimal

import pytest

from inventory.domain.entities.product import Product
from inventory.domain.value_objects.sku import SKU
from inventory.domain.value_objects.money import Money
from inventory.domain.enums.unit_of_measure import UnitOfMeasure
from inventory.domain.exceptions.domain_exceptions import ValidationException


class TestProduct:
    def test_create_product_success(self):
        product = Product(
            sku=SKU("PROD-001"),
            name="Widget A",
            description="A useful widget",
            unit_of_measure=UnitOfMeasure.UN,
            cost_price=Money(amount=Decimal("10.00")),
            selling_price=Money(amount=Decimal("25.00")),
        )
        assert product.name == "Widget A"
        assert str(product.sku) == "PROD-001"
        assert product.cost_price.amount == Decimal("10.00")
        assert product.selling_price.amount == Decimal("25.00")
        assert product.is_active is True

    def test_product_equality_by_id(self):
        pid = uuid.uuid4()
        p1 = Product(id=pid, sku=SKU("PROD-001"), name="A")
        p2 = Product(id=pid, sku=SKU("PROD-002"), name="B")  # same id, different attrs
        assert p1 == p2

    def test_product_inequality_different_id(self):
        p1 = Product(sku=SKU("PROD-001"), name="A")
        p2 = Product(sku=SKU("PROD-001"), name="A")
        assert p1 != p2  # Different auto-generated UUIDs

    def test_activate_deactivate(self):
        product = Product(sku=SKU("PROD-001"), name="Widget")
        assert product.is_active is True
        product.deactivate()
        assert product.is_active is False
        product.activate()
        assert product.is_active is True

    def test_calculate_margin(self):
        product = Product(
            sku=SKU("PROD-001"),
            name="Widget",
            cost_price=Money(amount=Decimal("10.00")),
            selling_price=Money(amount=Decimal("25.00")),
        )
        margin = product.calculate_margin()
        assert margin.amount == Decimal("15.00")

    def test_calculate_margin_percent(self):
        product = Product(
            sku=SKU("PROD-001"),
            name="Widget",
            cost_price=Money(amount=Decimal("20.00")),
            selling_price=Money(amount=Decimal("80.00")),
        )
        pct = product.calculate_margin_percent()
        assert pct == Decimal("75.00")  # (80-20)/80 * 100

    def test_selling_price_lower_than_cost_raises(self):
        with pytest.raises(ValidationException):
            Product(
                sku=SKU("PROD-001"),
                name="Widget",
                cost_price=Money(amount=Decimal("50.00")),
                selling_price=Money(amount=Decimal("30.00")),
            )

    def test_update_prices(self):
        product = Product(
            sku=SKU("PROD-001"),
            name="Widget",
            cost_price=Money(amount=Decimal("10.00")),
            selling_price=Money(amount=Decimal("20.00")),
        )
        product.update_prices(
            cost=Money(amount=Decimal("15.00")),
            selling=Money(amount=Decimal("30.00")),
        )
        assert product.cost_price.amount == Decimal("15.00")
        assert product.selling_price.amount == Decimal("30.00")
