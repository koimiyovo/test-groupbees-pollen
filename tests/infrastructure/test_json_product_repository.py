from stock.domain.model.product import Product, Sku
from stock.infrastructure.adapter.outbound.json_product_repository import JsonProductRepository


def test_given_saved_product_when_reloading_from_file_then_it_is_identical(tmp_path):
    path = tmp_path / "stock.json"
    product = Product(Sku("A1"), "Vis", 7, 2)
    JsonProductRepository(path).save(product)

    assert JsonProductRepository(path).find_by_sku(Sku("A1")) == product


def test_given_no_file_when_finding_all_then_empty_list_is_returned(tmp_path):
    assert JsonProductRepository(tmp_path / "none.json").find_all() == []
