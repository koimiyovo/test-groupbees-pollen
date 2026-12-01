from __future__ import annotations

from dataclasses import dataclass, replace

from stock.domain.error.errors import InsufficientStock, InvalidQuantity


@dataclass(frozen=True)
class Sku:
    value: str

    def __post_init__(self) -> None:
        if not self.value.strip():
            raise ValueError("Le SKU ne peut pas être vide")


@dataclass(frozen=True)
class Product:
    sku: Sku
    name: str
    quantity: int = 0
    reorder_threshold: int = 0

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("Le nom ne peut pas être vide")
        if self.quantity < 0 or self.reorder_threshold < 0:
            raise InvalidQuantity("Les quantités ne peuvent pas être négatives")

    def receive(self, amount: int) -> Product:
        if amount <= 0:
            raise InvalidQuantity("La quantité reçue doit être positive")
        return replace(self, quantity=self.quantity + amount)

    def ship(self, amount: int) -> Product:
        if amount <= 0:
            raise InvalidQuantity("La quantité sortie doit être positive")
        if amount > self.quantity:
            raise InsufficientStock(
                f"Stock insuffisant pour {self.sku.value}: {self.quantity} < {amount}"
            )
        return replace(self, quantity=self.quantity - amount)

    @property
    def needs_reorder(self) -> bool:
        return self.quantity <= self.reorder_threshold
