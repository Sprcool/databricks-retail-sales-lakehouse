"""Synthetic retail POS data generator (deterministic, with exact injected defects).

make_masters  -> store and product reference data
make_day      -> one day of POS order lines + the expected counts for tests
write_csv     -> writes a DataFrame into <root>/<source>/yyyy/mm/dd/
"""
import os
import numpy as np
import pandas as pd
from datetime import date


def make_masters(seed=42):
    rng = np.random.default_rng(seed)
    stores = pd.DataFrame({
        "store_id": [str(i) for i in range(1, 201)],
        "store_name": [f"Store {i:03d}" for i in range(1, 201)],
        "region": rng.choice(["NORTH", "SOUTH", "EAST", "WEST"], 200)})
    lp = np.round(rng.uniform(2, 250, 5000), 2)
    products = pd.DataFrame({
        "product_id": [str(i) for i in range(1, 5001)],
        "product_name": [f"Product {i:04d}" for i in range(1, 5001)],
        "category": rng.choice(["Grocery", "Apparel", "Electronics", "Home", "Beauty"], 5000),
        "list_price": lp,
        "unit_cost": np.round(lp * rng.uniform(0.4, 0.7, 5000), 2)})
    return stores, products


def make_day(day: date, products, n=200_000, dup_rate=0.01, seed=42):
    rng = np.random.default_rng([seed, day.toordinal()])   # independent, repeatable stream per day
    p_idx = rng.integers(0, len(products), n)
    price = np.round(products["list_price"].to_numpy()[p_idx] * rng.uniform(0.8, 1.0, n), 2)
    df = pd.DataFrame({
        "order_line_id": [f"{day:%Y%m%d}-{i:07d}" for i in range(n)],
        "order_ts": pd.Timestamp(day) + pd.to_timedelta(rng.integers(0, 86400, n), unit="s"),
        "store_id": rng.integers(1, 201, n).astype(str),
        "product_id": products["product_id"].to_numpy()[p_idx],
        "quantity": rng.integers(1, 6, n),
        "unit_price": price,
        "customer_email": [f"user{x}@example.com" for x in rng.integers(1, 500_000, n)]})

    # disjoint defect slices -> exact, assertable counts
    k = [round(n * 0.005), round(n * 0.003), 50, 20]          # null price, bad qty, orphan store, future date
    cuts = np.cumsum(k)
    perm = rng.permutation(n)
    null_i, neg_i, orph_i, fut_i = np.split(perm[:cuts[-1]], cuts[:-1])
    df.loc[null_i, "unit_price"] = np.nan
    df.loc[neg_i, "quantity"] = -1
    df.loc[orph_i, "store_id"] = "9999"
    df.loc[fut_i, "order_ts"] = pd.Timestamp.now().normalize() + pd.Timedelta(days=30)

    n_dup = round(n * dup_rate)                                # duplicates come from clean rows only
    dups = df.iloc[perm[cuts[-1]: cuts[-1] + n_dup]]
    out = pd.concat([df, dups], ignore_index=True).sample(frac=1, random_state=1).reset_index(drop=True)
    expected = {"rows_in": n + n_dup, "dups": n_dup, "quarantined": int(cuts[-1]),
                "good": n - int(cuts[-1])}
    return out, expected


def write_csv(df, root, source, day):
    d = f"{root}/{source}/{day:%Y/%m/%d}"
    os.makedirs(d, exist_ok=True)
    name = source.replace("/", "_")                            # masters/store -> masters_store
    df.to_csv(f"{d}/{name}_{day:%Y%m%d}.csv", index=False)