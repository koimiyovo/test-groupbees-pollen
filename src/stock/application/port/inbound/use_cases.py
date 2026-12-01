from __future__ import annotations

from typing import Protocol

from stock.domain.model.product import Product


class RegisterProduct(Protocol):
    def execute(self, sku: str, name: str, reorder_threshold: int = 0) -> Product: ...


class ReceiveStock(Protocol):
    def execute(self, sku: str, amount: int) -> Product: ...


class ShipStock(Protocol):
    def execute(self, sku: str, amount: int) -> Product: ...


class ListProducts(Protocol):
    def execute(self) -> list[Product]: ...


class ListProductsToReorder(Protocol):
    def execute(self) -> list[Product]: ...
