"""Unit tests for StockItem domain entity."""

import uuid

import pytest

from inventory.domain.entities.stock_item import StockItem
from inventory.domain.value_objects.stock_threshold import StockThreshold
from inventory.domain.exceptions.stock_exceptions import InsufficientStockException


class TestStockItem:
    def test_add_quantity(self):
        item = StockItem(product_id=uuid.uuid4(), quantity=10)
        item.add_quantity(5)
        assert item.quantity == 15

    def test_remove_quantity_success(self):
        item = StockItem(product_id=uuid.uuid4(), quantity=20)
        item.remove_quantity(5)
        assert item.quantity == 15

    def test_remove_quantity_insufficient_raises(self):
        item = StockItem(product_id=uuid.uuid4(), quantity=5)
        with pytest.raises(InsufficientStockException):
            item.remove_quantity(10)

    def test_can_fulfill(self):
        item = StockItem(product_id=uuid.uuid4(), quantity=10)
        assert item.can_fulfill(5) is True
        assert item.can_fulfill(10) is True
        assert item.can_fulfill(11) is False

    def test_is_low_stock(self):
        threshold = StockThreshold(min_stock=10, ideal_stock=50)
        item = StockItem(product_id=uuid.uuid4(), quantity=5, threshold=threshold)
        assert item.is_low_stock() is True

        item.add_quantity(10)
        assert item.is_low_stock() is False

    def test_restock_suggestion(self):
        threshold = StockThreshold(min_stock=10, ideal_stock=100)
        item = StockItem(product_id=uuid.uuid4(), quantity=25, threshold=threshold)
        assert item.restock_suggestion() == 75.0

        item.quantity = 120
        assert item.restock_suggestion() == 0.0

    def test_reserve_and_release(self):
        item = StockItem(product_id=uuid.uuid4(), quantity=20)
        item.reserve(8)
        assert item.quantity == 12
        item.release(8)
        assert item.quantity == 20

    def test_add_negative_raises(self):
        item = StockItem(product_id=uuid.uuid4(), quantity=10)
        with pytest.raises(ValueError):
            item.add_quantity(-5)
