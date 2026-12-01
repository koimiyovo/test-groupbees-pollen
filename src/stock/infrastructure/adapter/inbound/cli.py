from __future__ import annotations

import argparse

from stock.application.port.inbound.use_cases import (
    ListProducts,
    ListProductsToReorder,
    ReceiveStock,
    RegisterProduct,
    ShipStock,
)
from stock.domain.error.errors import DomainError
from stock.domain.model.product import Product


def _fmt(p: Product) -> str:
    flag = "  [À RÉAPPROVISIONNER]" if p.needs_reorder else ""
    return f"{p.sku.value:<12} {p.name:<24} {p.quantity:>6}{flag}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="stock")
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="enregistrer un produit")
    add.add_argument("sku")
    add.add_argument("name")
    add.add_argument("--threshold", type=int, default=0)

    for name in ("receive", "ship"):
        cmd = sub.add_parser(name)
        cmd.add_argument("sku")
        cmd.add_argument("amount", type=int)

    sub.add_parser("list")
    sub.add_parser("reorder")
    return parser


class Cli:
    def __init__(
        self,
        register: RegisterProduct,
        receive: ReceiveStock,
        ship: ShipStock,
        list_products: ListProducts,
        to_reorder: ListProductsToReorder,
    ) -> None:
        self._register = register
        self._receive = receive
        self._ship = ship
        self._list = list_products
        self._to_reorder = to_reorder

    def run(self, argv: list[str] | None = None) -> int:
        args = build_parser().parse_args(argv)
        try:
            match args.command:
                case "add":
                    print(_fmt(self._register.execute(args.sku, args.name, args.threshold)))
                case "receive":
                    print(_fmt(self._receive.execute(args.sku, args.amount)))
                case "ship":
                    print(_fmt(self._ship.execute(args.sku, args.amount)))
                case "list":
                    for p in self._list.execute():
                        print(_fmt(p))
                case "reorder":
                    for p in self._to_reorder.execute():
                        print(_fmt(p))
        except (DomainError, ValueError) as e:
            print(f"Erreur : {e}")
            return 1
        return 0
