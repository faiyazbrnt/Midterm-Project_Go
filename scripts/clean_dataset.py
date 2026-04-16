from __future__ import annotations

import csv
import os
import statistics
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT_DIR / "data" / "raw" / "retail_transactions_raw.csv"
PROCESSED_PATH = ROOT_DIR / "data" / "processed" / "retail_transactions_clean.csv"

PH_REGION_MAP = {
    "North": "NCR",
    "South": "CALABARZON",
    "East": "Central Luzon",
    "West": "Central Visayas",
    "Central": "Davao Region",
    "Metro Manila": "NCR",
    "NCR / Metro Manila": "NCR",
    "National Capital Region": "NCR",
}

ALLOWED_REGIONS = {
    "NCR",
    "CALABARZON",
    "Central Luzon",
    "Central Visayas",
    "Western Visayas",
    "Davao Region",
    "Northern Mindanao",
    "Bicol Region",
    "Ilocos Region",
}

MIN_UNIT_PRICE = 50.0
MAX_UNIT_PRICE = 5000.0
MAX_DISCOUNT = 0.30
PHP_PER_USD = float(os.getenv("PHP_PER_USD", "58.50"))


def main() -> None:
    try:
        import pandas as pd
    except ModuleNotFoundError:
        _clean_with_csv_fallback()
        return

    frame = pd.read_csv(RAW_PATH, parse_dates=["order_date"])
    cleaned = _clean_frame(frame)
    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(PROCESSED_PATH, index=False)
    print(_summary_dict(len(frame), len(cleaned), str(PROCESSED_PATH)))


def _clean_frame(frame):
    import pandas as pd

    cleaned = frame.copy()
    cleaned["region"] = cleaned["region"].astype(str).str.strip().replace(PH_REGION_MAP)
    cleaned.loc[~cleaned["region"].isin(ALLOWED_REGIONS), "region"] = "NCR"

    cleaned["payment_method"] = cleaned["payment_method"].fillna("Cash")
    cleaned["quantity"] = pd.to_numeric(cleaned["quantity"], errors="coerce").fillna(1).astype(int)
    cleaned["shipping_days"] = pd.to_numeric(cleaned["shipping_days"], errors="coerce").fillna(1).astype(int)
    cleaned["unit_price"] = pd.to_numeric(cleaned["unit_price"], errors="coerce")
    cleaned["discount"] = pd.to_numeric(cleaned["discount"], errors="coerce")

    cleaned["unit_price"] = cleaned["unit_price"].clip(lower=MIN_UNIT_PRICE, upper=MAX_UNIT_PRICE)
    cleaned["discount"] = cleaned["discount"].fillna(cleaned["discount"].median()).clip(lower=0.0, upper=MAX_DISCOUNT)

    if _looks_like_usd_dataset(cleaned["unit_price"]):
        cleaned["unit_price"] = (cleaned["unit_price"] * PHP_PER_USD).round(2)

    cleaned["sales_amount"] = (cleaned["quantity"] * cleaned["unit_price"] * (1 - cleaned["discount"])).round(2)
    cleaned = cleaned.dropna(subset=["order_date", "order_id", "customer_id", "category", "sub_category", "product_name"])
    cleaned = cleaned[(cleaned["sales_amount"] > 0) & (cleaned["unit_price"] > 0)]

    q1 = cleaned["sales_amount"].quantile(0.25)
    q3 = cleaned["sales_amount"].quantile(0.75)
    iqr = q3 - q1
    lower_bound = max(0, q1 - 1.5 * iqr)
    upper_bound = q3 + 1.5 * iqr
    cleaned = cleaned[(cleaned["sales_amount"] >= lower_bound) & (cleaned["sales_amount"] <= upper_bound)].copy()

    min_sales = cleaned["sales_amount"].min()
    max_sales = cleaned["sales_amount"].max()
    sales_range = max_sales - min_sales or 1
    cleaned["normalized_sales"] = ((cleaned["sales_amount"] - min_sales) / sales_range).round(4)

    cleaned["order_date"] = cleaned["order_date"].dt.strftime("%Y-%m-%d")
    cleaned["unit_price"] = cleaned["unit_price"].round(2)
    cleaned["discount"] = cleaned["discount"].round(2)
    cleaned["sales_amount"] = cleaned["sales_amount"].round(2)
    cleaned["normalized_sales"] = cleaned["normalized_sales"].round(4)
    cleaned["shipping_days"] = cleaned["shipping_days"].astype(int)
    cleaned["quantity"] = cleaned["quantity"].astype(int)

    return cleaned


def _looks_like_usd_dataset(unit_prices) -> bool:
    median_price = float(unit_prices.median())
    max_price = float(unit_prices.max())
    return median_price < 1000 and max_price <= 1500


def _summary_dict(raw_rows: int, clean_rows: int, output: str) -> dict[str, int | str]:
    return {
        "raw_rows": raw_rows,
        "clean_rows": clean_rows,
        "removed_outliers": raw_rows - clean_rows,
        "output": output,
    }


def _quantile(sorted_values: list[float], quantile: float) -> float:
    position = (len(sorted_values) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    fraction = position - lower
    return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * fraction


def _clean_with_csv_fallback() -> None:
    with RAW_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    unit_prices = [float(row["unit_price"]) for row in rows if row["unit_price"] not in ("", None)]
    discounts = [float(row["discount"]) for row in rows if row["discount"] not in ("", None)]
    median_discount = statistics.median(discounts)

    cleaned_rows: list[dict[str, object]] = []
    for row in rows:
        region = (row["region"] or "").strip()
        region = PH_REGION_MAP.get(region, region)
        if region not in ALLOWED_REGIONS:
            region = "NCR"

        quantity = int(row["quantity"]) if row["quantity"] else 1
        unit_price = float(row["unit_price"]) if row["unit_price"] else MIN_UNIT_PRICE
        discount = float(row["discount"]) if row["discount"] else float(median_discount)
        payment_method = row["payment_method"] or "Cash"
        shipping_days = int(row["shipping_days"]) if row["shipping_days"] else 1

        unit_price = min(max(unit_price, MIN_UNIT_PRICE), MAX_UNIT_PRICE)
        discount = min(max(discount, 0.0), MAX_DISCOUNT)

        if _looks_like_usd_values(unit_prices):
            unit_price = round(unit_price * PHP_PER_USD, 2)

        sales_amount = round(quantity * unit_price * (1 - discount), 2)

        cleaned_rows.append(
            {
                "order_id": row["order_id"],
                "order_date": row["order_date"],
                "customer_id": row["customer_id"],
                "region": region,
                "category": row["category"],
                "sub_category": row["sub_category"],
                "product_name": row["product_name"],
                "quantity": quantity,
                "unit_price": round(unit_price, 2),
                "discount": round(discount, 2),
                "sales_amount": sales_amount,
                "shipping_days": shipping_days,
                "payment_method": payment_method,
            }
        )

    sales_values = sorted(float(row["sales_amount"]) for row in cleaned_rows)
    q1 = _quantile(sales_values, 0.25)
    q3 = _quantile(sales_values, 0.75)
    iqr = q3 - q1
    lower_bound = max(0, q1 - 1.5 * iqr)
    upper_bound = q3 + 1.5 * iqr

    cleaned = [row for row in cleaned_rows if lower_bound <= float(row["sales_amount"]) <= upper_bound]

    min_sales = min(float(row["sales_amount"]) for row in cleaned)
    max_sales = max(float(row["sales_amount"]) for row in cleaned)
    scale = max_sales - min_sales or 1
    for row in cleaned:
        row["normalized_sales"] = round((float(row["sales_amount"]) - min_sales) / scale, 4)

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(cleaned[0].keys())
    with PROCESSED_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned)

    print(_summary_dict(len(rows), len(cleaned), str(PROCESSED_PATH)))


def _looks_like_usd_values(values: list[float]) -> bool:
    if not values:
        return False

    return statistics.median(values) < 1000 and max(values) <= 1500


if __name__ == "__main__":
    main()
