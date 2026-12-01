from __future__ import annotations

from typing import Protocol

from stock.domain.model.product import Product, Sku


class ProductRepository(Protocol):
    def save(self, product: Product) -> None: ...

    def find_by_sku(self, sku: Sku) -> Product | None: ...

    def find_all(self) -> list[Product]: ...
