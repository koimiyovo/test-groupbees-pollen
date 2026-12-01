from stock.domain.model.product import Product, Sku


class InMemoryProductRepository:
    def __init__(self) -> None:
        self._store: dict[Sku, Product] = {}

    def save(self, product: Product) -> None:
        self._store[product.sku] = product

    def find_by_sku(self, sku: Sku) -> Product | None:
        return self._store.get(sku)

    def find_all(self) -> list[Product]:
        return list(self._store.values())
