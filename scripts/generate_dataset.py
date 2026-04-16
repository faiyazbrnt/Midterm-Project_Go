from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT_DIR / "data" / "raw" / "retail_transactions_raw.csv"

ROW_COUNT = 15000
RANDOM_SEED = 42

REGIONS = [
    ("NCR", 0.26),
    ("CALABARZON", 0.18),
    ("Central Luzon", 0.14),
    ("Central Visayas", 0.09),
    ("Western Visayas", 0.09),
    ("Davao Region", 0.09),
    ("Northern Mindanao", 0.07),
    ("Bicol Region", 0.05),
    ("Ilocos Region", 0.03),
]

CATEGORIES = {
    "Electronics": {
        "products": ["Smartphone", "Bluetooth Speaker", "Tablet", "Wireless Earbuds"],
        "price_range": (1500, 5000),
    },
    "Office Supplies": {
        "products": ["Printer Paper", "Ballpen Set", "Desk Lamp", "Notebook"],
        "price_range": (50, 1200),
    },
    "Furniture": {
        "products": ["Office Chair", "Study Desk", "Bookshelf", "Cabinet"],
        "price_range": (900, 5000),
    },
    "Home Goods": {
        "products": ["Rice Cooker", "Cookware Set", "Electric Fan", "Vacuum Cleaner"],
        "price_range": (120, 3000),
    },
    "Accessories": {
        "products": ["Backpack", "Phone Case", "Charging Cable", "Watch Strap"],
        "price_range": (80, 2500),
    },
}

PAYMENTS = ["Cash", "Card", "GCash", "Maya", "Bank Transfer", "Cash on Delivery"]
ORDER_DATE_START = datetime(2024, 1, 1)
ORDER_DATE_RANGE_DAYS = 1095  # Inclusive range through 2026-12-31


def weighted_region_choice() -> str:
    roll = random.random()
    running_total = 0.0
    for region, weight in REGIONS:
        running_total += weight
        if roll <= running_total:
            return region
    return REGIONS[-1][0]


def build_row(index: int) -> dict[str, object]:
    category = random.choice(list(CATEGORIES.keys()))
    category_info = CATEGORIES[category]
    product = random.choice(category_info["products"])
    order_date = ORDER_DATE_START + timedelta(days=random.randint(0, ORDER_DATE_RANGE_DAYS))
    quantity = random.randint(1, 8)
    unit_price = round(random.uniform(*category_info["price_range"]), 2)
    discount = round(random.uniform(0.0, 0.30), 2)
    sales_amount = round(quantity * unit_price * (1 - discount), 2)
    shipping_days = random.randint(1, 8)
    payment_method = random.choice(PAYMENTS)

    # Preserve a small amount of imperfect source data so the cleaner still has work to do.
    if index % 113 == 0:
        payment_method = None
    if index % 187 == 0:
        discount = None
    if index % 251 == 0:
        unit_price = round(unit_price * 1.75, 2)
        sales_amount = round(quantity * unit_price * 0.85, 2)

    return {
        "order_id": f"ORD-{index:05d}",
        "order_date": order_date.date().isoformat(),
        "customer_id": f"CUST-{random.randint(1000, 7800)}",
        "region": weighted_region_choice(),
        "category": category,
        "sub_category": product,
        "product_name": f"{product} {random.choice(['Standard', 'Plus', 'Pro', 'Lite'])}",
        "quantity": quantity,
        "unit_price": unit_price,
        "discount": discount,
        "sales_amount": sales_amount,
        "shipping_days": shipping_days,
        "payment_method": payment_method,
    }


def main() -> None:
    random.seed(RANDOM_SEED)
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    rows = [build_row(index) for index in range(1, ROW_COUNT + 1)]
    fieldnames = list(rows[0].keys())

    with RAW_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows):,} rows at {RAW_PATH}")


if __name__ == "__main__":
    main()
