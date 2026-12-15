import pytest

from common.config import Config

CFG = Config(catalog="retail_dev", landing_root="/Volumes/retail_dev/landing/raw")


def test_table_builds_fully_qualified_name():
    assert CFG.table("silver", "sales") == "retail_dev.silver.sales"


def test_table_rejects_unknown_schema():
    with pytest.raises(ValueError):
        CFG.table("silvr", "sales")


def test_landing_path_normalises_slashes():
    cfg = Config(catalog="c", landing_root="/Volumes/c/landing/raw/")
    assert cfg.landing_path("/pos/") == "/Volumes/c/landing/raw/pos/"


def test_empty_catalog_is_rejected():
    with pytest.raises(ValueError):
        Config(catalog="", landing_root="/x")


def test_environments_do_not_leak():
    prod = Config(catalog="retail_prod", landing_root="/x")
    assert prod.table("gold", "daily_sales").startswith("retail_prod.")
    assert "retail_dev" not in prod.table("gold", "daily_sales")