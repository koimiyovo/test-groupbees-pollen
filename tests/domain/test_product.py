import pytest

from stock.domain.error.errors import InsufficientStock, InvalidQuantity
from stock.domain.model.product import Product, Sku


def a_product(quantity: int = 10, threshold: int = 0) -> Product:
    return Product(Sku("A1"), "Vis", quantity, threshold)


def test_given_stock_of_10_when_receiving_5_then_quantity_is_15():
    assert a_product(10).receive(5).quantity == 15


def test_given_stock_of_10_when_shipping_4_then_quantity_is_6():
    assert a_product(10).ship(4).quantity == 6


def test_given_stock_of_3_when_shipping_5_then_insufficient_stock_is_raised():
    with pytest.raises(InsufficientStock):
        a_product(3).ship(5)


def test_given_any_product_when_receiving_zero_then_invalid_quantity_is_raised():
    with pytest.raises(InvalidQuantity):
        a_product().receive(0)


def test_given_quantity_at_threshold_when_checking_reorder_then_it_is_needed():
    assert a_product(quantity=5, threshold=5).needs_reorder is True


def test_given_quantity_above_threshold_when_checking_reorder_then_it_is_not_needed():
    assert a_product(quantity=6, threshold=5).needs_reorder is False
