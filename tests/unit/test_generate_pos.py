from datetime import date
from pathlib import Path
import sys

import pandas as pd

# Make the project root importable when this test is run from the unit-test directory.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from generate_pos import make_masters, make_day  # type: ignore[reportMissingImports]


def test_defect_counts_are_exact():
    _, products = make_masters()
    df, exp = make_day(date(2026, 12, 1), products, n=10_000)

    assert len(df) == exp["rows_in"] == 10_100
    assert df["unit_price"].isna().sum() == 50
    assert (df["quantity"] < 0).sum() == 30
    assert (df["store_id"] == "9999").sum() == 50
    assert df["order_line_id"].duplicated().sum() == 100


def test_generation_is_deterministic():
    _, products = make_masters()
    a, _ = make_day(date(2026, 12, 1), products, n=1_000)
    b, _ = make_day(date(2026, 12, 1), products, n=1_000)

    pd.testing.assert_frame_equal(a, b)