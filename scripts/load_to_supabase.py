from __future__ import annotations

import os
import csv
from pathlib import Path

import psycopg


ROOT_DIR = Path(__file__).resolve().parents[1]
PROCESSED_PATH = ROOT_DIR / "data" / "processed" / "retail_transactions_clean.csv"


def main() -> None:
    database_url = os.getenv("SUPABASE_DB_URL")
    if not database_url:
        raise RuntimeError("SUPABASE_DB_URL is not set. Add it to your environment before loading data.")

    with PROCESSED_PATH.open("r", encoding="utf-8", newline="") as handle:
        records = list(csv.DictReader(handle))

    insert_sql = """
        INSERT INTO retail_transactions (
            order_id,
            order_date,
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
        ) VALUES (
            %(order_id)s,
            %(order_date)s,
            %(customer_id)s,
            %(region)s,
            %(category)s,
            %(sub_category)s,
            %(product_name)s,
            %(quantity)s,
            %(unit_price)s,
            %(discount)s,
            %(sales_amount)s,
            %(normalized_sales)s,
            %(shipping_days)s,
            %(payment_method)s
        )
        ON CONFLICT (order_id) DO NOTHING
    """

    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cursor:
            cursor.executemany(insert_sql, records)
        conn.commit()

    print(f"Loaded {len(records):,} cleaned rows into Supabase.")


if __name__ == "__main__":
    main()
