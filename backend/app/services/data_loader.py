from __future__ import annotations

import csv
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Any

from app.config import settings


def _parse_row(row: dict[str, str]) -> dict[str, Any]:
    return {
        "order_id": row["order_id"],
        "order_date": date.fromisoformat(row["order_date"]),
        "customer_id": row["customer_id"],
        "region": row["region"],
        "category": row["category"],
        "sub_category": row["sub_category"],
        "product_name": row["product_name"],
        "quantity": int(row["quantity"]),
        "unit_price": float(row["unit_price"]),
        "discount": float(row["discount"]),
        "sales_amount": float(row["sales_amount"]),
        "normalized_sales": float(row["normalized_sales"]),
        "shipping_days": int(row["shipping_days"]),
        "payment_method": row["payment_method"],
    }


def _apply_filters(
    rows: list[dict[str, Any]],
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[dict[str, Any]]:
    filtered = rows
    if region:
        filtered = [row for row in filtered if row["region"] == region]
    if category:
        filtered = [row for row in filtered if row["category"] == category]
    if start_date:
        parsed_start = date.fromisoformat(start_date)
        filtered = [row for row in filtered if row["order_date"] >= parsed_start]
    if end_date:
        parsed_end = date.fromisoformat(end_date)
        filtered = [row for row in filtered if row["order_date"] <= parsed_end]
    return filtered


@lru_cache(maxsize=1)
def load_dataset() -> list[dict[str, Any]]:
    if settings.data_source_mode == "supabase" and settings.supabase_db_url:
        return _load_from_supabase()
    return _load_from_csv()


def refresh_dataset_cache() -> None:
    load_dataset.cache_clear()


def _load_from_csv() -> list[dict[str, Any]]:
    data_file = Path(settings.data_file)
    with data_file.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return [_parse_row(row) for row in reader]


def _load_from_supabase() -> list[dict[str, Any]]:
    import psycopg

    query = """
        SELECT
            order_id,
            order_date::text,
            customer_id,
            region,
            category,
            sub_category,
            product_name,
            quantity,
            unit_price,
            discount,
            sales_amount,
            normalized_sales,
            shipping_days,
            payment_method
        FROM retail_transactions
    """

    with psycopg.connect(settings.supabase_db_url) as conn:
        with conn.cursor(row_factory=psycopg.rows.dict_row) as cursor:
            cursor.execute(query)
            return [_parse_row(row) for row in cursor.fetchall()]


def get_filtered_data(
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 100,
) -> tuple[int, list[dict[str, Any]]]:
    rows = _apply_filters(
        load_dataset(),
        region=region,
        category=category,
        start_date=start_date,
        end_date=end_date,
    )
    rows = sorted(rows, key=lambda row: row["order_date"], reverse=True)
    total = len(rows)
    return total, rows[:limit]


def get_filter_options() -> dict[str, list[str]]:
    rows = load_dataset()
    return {
        "regions": sorted({row["region"] for row in rows}),
        "categories": sorted({row["category"] for row in rows}),
    }


def get_available_date_range() -> dict[str, str]:
    rows = load_dataset()
    dates = [row["order_date"] for row in rows]
    return {
        "min_date": min(dates).isoformat(),
        "max_date": max(dates).isoformat(),
    }
