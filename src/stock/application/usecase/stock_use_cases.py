from __future__ import annotations

from stock.application.port.outbound.product_repository import ProductRepository
from stock.domain.error.errors import ProductAlreadyExists, ProductNotFound
from stock.domain.model.product import Product, Sku


class RegisterProductUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def execute(self, sku: str, name: str, reorder_threshold: int = 0) -> Product:
        key = Sku(sku)
        if self._products.find_by_sku(key) is not None:
            raise ProductAlreadyExists(sku)
        product = Product(key, name, 0, reorder_threshold)
        self._products.save(product)
        return product


class _ProductMutation:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def _load(self, sku: str) -> Product:
        product = self._products.find_by_sku(Sku(sku))
        if product is None:
            raise ProductNotFound(sku)
        return product


class ReceiveStockUseCase(_ProductMutation):
    def execute(self, sku: str, amount: int) -> Product:
        updated = self._load(sku).receive(amount)
        self._products.save(updated)
        return updated


class ShipStockUseCase(_ProductMutation):
    def execute(self, sku: str, amount: int) -> Product:
        updated = self._load(sku).ship(amount)
        self._products.save(updated)
        return updated


class ListProductsUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def execute(self) -> list[Product]:
        return sorted(self._products.find_all(), key=lambda p: p.sku.value)


class ListProductsToReorderUseCase:
    def __init__(self, products: ProductRepository) -> None:
        self._products = products

    def execute(self) -> list[Product]:
        return [p for p in ListProductsUseCase(self._products).execute() if p.needs_reorder]
