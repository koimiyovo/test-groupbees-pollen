import pytest

from stock.application.usecase.stock_use_cases import (
    ListProductsToReorderUseCase,
    ReceiveStockUseCase,
    RegisterProductUseCase,
    ShipStockUseCase,
)
from stock.domain.error.errors import ProductAlreadyExists, ProductNotFound
from stock.domain.model.product import Sku
from tests.application.in_memory_product_repository import InMemoryProductRepository


def test_given_unknown_sku_when_registering_then_product_is_saved_with_zero_stock():
    repo = InMemoryProductRepository()

    RegisterProductUseCase(repo).execute("A1", "Vis")

    assert repo.find_by_sku(Sku("A1")).quantity == 0


def test_given_existing_sku_when_registering_then_already_exists_is_raised():
    repo = InMemoryProductRepository()
    RegisterProductUseCase(repo).execute("A1", "Vis")

    with pytest.raises(ProductAlreadyExists):
        RegisterProductUseCase(repo).execute("A1", "Vis")


def test_given_registered_product_when_receiving_then_stock_is_persisted():
    repo = InMemoryProductRepository()
    RegisterProductUseCase(repo).execute("A1", "Vis")

    ReceiveStockUseCase(repo).execute("A1", 8)

    assert repo.find_by_sku(Sku("A1")).quantity == 8


def test_given_unknown_sku_when_shipping_then_product_not_found_is_raised():
    with pytest.raises(ProductNotFound):
        ShipStockUseCase(InMemoryProductRepository()).execute("ZZ", 1)


def test_given_products_below_and_above_threshold_when_listing_reorder_then_only_low_ones_returned():
    repo = InMemoryProductRepository()
    RegisterProductUseCase(repo).execute("LOW", "Bas", 5)
    RegisterProductUseCase(repo).execute("OK", "Haut", 5)
    ReceiveStockUseCase(repo).execute("OK", 20)

    result = ListProductsToReorderUseCase(repo).execute()

    assert [p.sku.value for p in result] == ["LOW"]
