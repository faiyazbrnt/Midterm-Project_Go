from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT_DIR / "data" / "raw" / "retail_transactions_raw.csv"

ROW_COUNT = 15000
random.seed(42)

REGIONS = ["North", "South", "East", "West", "Central"]
CATEGORIES = {
    "Electronics": ["Laptop", "Headphones", "Monitor", "Keyboard"],
    "Office Supplies": ["Printer Paper", "Stapler", "Desk Lamp", "Notebook"],
    "Furniture": ["Office Chair", "Standing Desk", "Bookshelf", "Cabinet"],
    "Home Goods": ["Blender", "Cookware Set", "Vacuum", "Air Purifier"],
    "Accessories": ["Backpack", "Mouse", "Phone Case", "USB Hub"],
}
PAYMENTS = ["Card", "Bank Transfer", "Cash on Delivery", "E-Wallet"]


def build_row(index: int) -> dict[str, object]:
    category = random.choice(list(CATEGORIES.keys()))
    product = random.choice(CATEGORIES[category])
    order_date = datetime(2023, 1, 1) + timedelta(days=random.randint(0, 730))
    quantity = max(1, round(random.gammavariate(alpha=3, beta=1)))
    unit_price = round(random.uniform(12, 950), 2)
    discount = round(random.choice([0, 0.03, 0.05, 0.08, 0.1, 0.12, 0.15]), 2)
    sales_amount = round(quantity * unit_price * (1 - discount), 2)
    shipping_days = max(1, round(random.gauss(mu=4, sigma=1.5)))
    payment_method = random.choice(PAYMENTS)

    if index % 113 == 0:
        payment_method = None
    if index % 187 == 0:
        discount = None
    if index % 251 == 0:
        sales_amount *= 6

    return {
        "order_id": f"ORD-{index:05d}",
        "order_date": order_date.date().isoformat(),
        "customer_id": f"CUST-{random.randint(1000, 4800)}",
        "region": random.choice(REGIONS),
        "category": category,
        "sub_category": product,
        "product_name": f"{product} {random.choice(['Standard', 'Plus', 'Pro', 'Lite'])}",
        "quantity": int(quantity),
        "unit_price": unit_price,
        "discount": discount,
        "sales_amount": round(sales_amount, 2),
        "shipping_days": shipping_days,
        "payment_method": payment_method,
    }


def main() -> None:
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    rows = [build_row(index) for index in range(1, ROW_COUNT + 1)]
    fieldnames = list(rows[0].keys())

    import csv

    with RAW_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows):,} rows at {RAW_PATH}")


if __name__ == "__main__":
    main()
