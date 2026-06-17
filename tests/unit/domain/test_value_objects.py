"""Unit tests for Value Objects."""

from decimal import Decimal

import pytest

from inventory.domain.value_objects.money import Money
from inventory.domain.value_objects.sku import SKU
from inventory.domain.value_objects.email import Email
from inventory.domain.value_objects.cnpj import CNPJ
from inventory.domain.value_objects.stock_threshold import StockThreshold
from inventory.domain.exceptions.domain_exceptions import ValidationException


class TestMoney:
    def test_create_money(self):
        m = Money(amount=Decimal("100.50"), currency="BRL")
        assert m.amount == Decimal("100.50")
        assert m.currency == "BRL"

    def test_add_same_currency(self):
        m1 = Money(amount=Decimal("10"), currency="BRL")
        m2 = Money(amount=Decimal("20"), currency="BRL")
        result = m1 + m2
        assert result.amount == Decimal("30")

    def test_add_different_currency_raises(self):
        m1 = Money(amount=Decimal("10"), currency="BRL")
        m2 = Money(amount=Decimal("20"), currency="USD")
        with pytest.raises(ValidationException):
            m1 + m2

    def test_negative_amount_raises(self):
        with pytest.raises(ValidationException):
            Money(amount=Decimal("-10"))

    def test_multiply(self):
        m = Money(amount=Decimal("10.00"), currency="BRL")
        result = m * 3
        assert result.amount == Decimal("30.00")


class TestSKU:
    def test_valid_sku(self):
        sku = SKU("PROD-001")
        assert str(sku) == "PROD-001"

    def test_lowercase_raises(self):
        with pytest.raises(ValidationException):
            SKU("prod-001")

    def test_too_short_raises(self):
        with pytest.raises(ValidationException):
            SKU("AB")


class TestEmail:
    def test_valid_email(self):
        e = Email("user@example.com")
        assert str(e) == "user@example.com"

    def test_invalid_email_raises(self):
        with pytest.raises(ValidationException):
            Email("not-an-email")


class TestCNPJ:
    def test_valid_cnpj_raw(self):
        # Valid CNPJ: 11222333000181
        cnpj = CNPJ("11222333000181")
        assert cnpj.raw == "11222333000181"
        assert cnpj.formatted == "11.222.333/0001-81"

    def test_valid_cnpj_formatted(self):
        cnpj = CNPJ("11.222.333/0001-81")
        assert cnpj.raw == "11222333000181"

    def test_invalid_cnpj_raises(self):
        with pytest.raises(ValidationException):
            CNPJ("00000000000000")


class TestStockThreshold:
    def test_valid_threshold(self):
        t = StockThreshold(min_stock=10, ideal_stock=100)
        assert t.min_stock == 10
        assert t.ideal_stock == 100

    def test_min_exceeds_ideal_raises(self):
        with pytest.raises(ValidationException):
            StockThreshold(min_stock=100, ideal_stock=10)

    def test_is_below_minimum(self):
        t = StockThreshold(min_stock=10, ideal_stock=50)
        assert t.is_below_minimum(5) is True
        assert t.is_below_minimum(10) is False

    def test_restock_suggestion(self):
        t = StockThreshold(min_stock=10, ideal_stock=50)
        assert t.restock_suggestion(20) == 30.0
        assert t.restock_suggestion(60) == 0.0
