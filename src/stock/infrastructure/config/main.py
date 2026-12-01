"""Composition root : seul endroit qui instancie les implémentations concrètes."""
from __future__ import annotations

import os
import sys
from pathlib import Path

from stock.application.usecase.stock_use_cases import (
    ListProductsToReorderUseCase,
    ListProductsUseCase,
    ReceiveStockUseCase,
    RegisterProductUseCase,
    ShipStockUseCase,
)
from stock.infrastructure.adapter.inbound.cli import Cli
from stock.infrastructure.adapter.outbound.json_product_repository import JsonProductRepository


def build_cli(data_file: Path) -> Cli:
    repo = JsonProductRepository(data_file)
    return Cli(
        RegisterProductUseCase(repo),
        ReceiveStockUseCase(repo),
        ShipStockUseCase(repo),
        ListProductsUseCase(repo),
        ListProductsToReorderUseCase(repo),
    )


def main() -> None:
    data_file = Path(os.environ.get("STOCK_FILE", "stock.json"))
    sys.exit(build_cli(data_file).run())


if __name__ == "__main__":
    main()
