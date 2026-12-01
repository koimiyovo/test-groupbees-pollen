from __future__ import annotations

import json
from pathlib import Path

from stock.domain.model.product import Product, Sku


class JsonProductRepository:
    """Adapter sortant : persiste les produits dans un fichier JSON."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def save(self, product: Product) -> None:
        data = self._read()
        data[product.sku.value] = {
            "name": product.name,
            "quantity": product.quantity,
            "reorder_threshold": product.reorder_threshold,
        }
        self._path.write_text(json.dumps(data, indent=2, ensure_ascii=False))

    def find_by_sku(self, sku: Sku) -> Product | None:
        raw = self._read().get(sku.value)
        return self._to_domain(sku.value, raw) if raw else None

    def find_all(self) -> list[Product]:
        return [self._to_domain(k, v) for k, v in self._read().items()]

    def _read(self) -> dict:
        if not self._path.exists():
            return {}
        return json.loads(self._path.read_text())

    @staticmethod
    def _to_domain(sku: str, raw: dict) -> Product:
        return Product(Sku(sku), raw["name"], raw["quantity"], raw["reorder_threshold"])
