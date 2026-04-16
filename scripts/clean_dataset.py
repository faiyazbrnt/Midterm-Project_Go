from __future__ import annotations

import csv
import statistics
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT_DIR / "data" / "raw" / "retail_transactions_raw.csv"
PROCESSED_PATH = ROOT_DIR / "data" / "processed" / "retail_transactions_clean.csv"


def main() -> None:
    try:
        import pandas as pd
    except ModuleNotFoundError:
        _clean_with_csv_fallback()
        return

    frame = pd.read_csv(RAW_PATH, parse_dates=["order_date"])
    frame["payment_method"] = frame["payment_method"].fillna("Unknown")
    frame["discount"] = frame["discount"].fillna(frame["discount"].median())

    q1 = frame["sales_amount"].quantile(0.25)
    q3 = frame["sales_amount"].quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    cleaned = frame[(frame["sales_amount"] >= lower_bound) & (frame["sales_amount"] <= upper_bound)].copy()
    min_sales = cleaned["sales_amount"].min()
    max_sales = cleaned["sales_amount"].max()
    cleaned["normalized_sales"] = (cleaned["sales_amount"] - min_sales) / (max_sales - min_sales)
    cleaned["normalized_sales"] = cleaned["normalized_sales"].round(4)

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(PROCESSED_PATH, index=False)

    print({"raw_rows": len(frame), "clean_rows": len(cleaned), "removed_outliers": len(frame) - len(cleaned), "output": str(PROCESSED_PATH)})


def _quantile(sorted_values: list[float], quantile: float) -> float:
    position = (len(sorted_values) - 1) * quantile
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    fraction = position - lower
    return sorted_values[lower] + (sorted_values[upper] - sorted_values[lower]) * fraction


def _clean_with_csv_fallback() -> None:
    with RAW_PATH.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    discounts = [float(row["discount"]) for row in rows if row["discount"] not in ("", None)]
    median_discount = statistics.median(discounts)

    for row in rows:
        row["payment_method"] = row["payment_method"] or "Unknown"
        row["discount"] = float(row["discount"]) if row["discount"] else float(median_discount)
        row["quantity"] = int(row["quantity"])
        row["unit_price"] = float(row["unit_price"])
        row["sales_amount"] = float(row["sales_amount"])
        row["shipping_days"] = int(row["shipping_days"])

    sales_values = sorted(row["sales_amount"] for row in rows)
    q1 = _quantile(sales_values, 0.25)
    q3 = _quantile(sales_values, 0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    cleaned = [row for row in rows if lower_bound <= row["sales_amount"] <= upper_bound]

    min_sales = min(row["sales_amount"] for row in cleaned)
    max_sales = max(row["sales_amount"] for row in cleaned)
    scale = max_sales - min_sales or 1
    for row in cleaned:
        row["normalized_sales"] = round((row["sales_amount"] - min_sales) / scale, 4)

    PROCESSED_PATH.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(cleaned[0].keys())
    with PROCESSED_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned)

    print({"raw_rows": len(rows), "clean_rows": len(cleaned), "removed_outliers": len(rows) - len(cleaned), "output": str(PROCESSED_PATH)})


if __name__ == "__main__":
    main()
