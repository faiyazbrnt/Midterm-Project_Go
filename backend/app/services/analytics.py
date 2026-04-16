from __future__ import annotations

from collections import defaultdict
from datetime import date

from app.services.data_loader import load_dataset


def _filter_rows(
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> list[dict]:
    rows = load_dataset()
    if region:
        rows = [row for row in rows if row["region"] == region]
    if category:
        rows = [row for row in rows if row["category"] == category]
    if start_date:
        parsed_start = date.fromisoformat(start_date)
        rows = [row for row in rows if row["order_date"] >= parsed_start]
    if end_date:
        parsed_end = date.fromisoformat(end_date)
        rows = [row for row in rows if row["order_date"] <= parsed_end]
    return rows


def get_kpis(
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, float | int]:
    rows = _filter_rows(region=region, category=category, start_date=start_date, end_date=end_date)
    if not rows:
        return {
            "total_orders": 0,
            "total_revenue": 0.0,
            "average_order_value": 0.0,
            "active_regions": 0,
            "average_discount": 0.0,
        }

    total_orders = len({row["order_id"] for row in rows})
    total_revenue = float(round(sum(row["sales_amount"] for row in rows), 2))
    average_order_value = float(round(total_revenue / total_orders, 2))
    active_regions = len({row["region"] for row in rows})
    average_discount = float(round(sum(row["discount"] for row in rows) / len(rows), 4))

    return {
        "total_orders": total_orders,
        "total_revenue": total_revenue,
        "average_order_value": average_order_value,
        "active_regions": active_regions,
        "average_discount": average_discount,
    }


def get_top_categories(
    region: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = 10,
) -> dict[str, list[dict[str, float | int | str]]]:
    rows = _filter_rows(region=region, start_date=start_date, end_date=end_date)
    grouped: dict[str, dict[str, float | int | set[str]]] = defaultdict(
        lambda: {"revenue": 0.0, "orders": set(), "quantity_total": 0, "row_count": 0}
    )

    for row in rows:
        bucket = grouped[row["category"]]
        bucket["revenue"] += row["sales_amount"]
        bucket["orders"].add(row["order_id"])
        bucket["quantity_total"] += row["quantity"]
        bucket["row_count"] += 1

    items = []
    for category_name, values in grouped.items():
        items.append(
            {
                "category": category_name,
                "revenue": round(values["revenue"], 2),
                "orders": len(values["orders"]),
                "average_quantity": round(values["quantity_total"] / values["row_count"], 2),
            }
        )

    items.sort(key=lambda item: (item["revenue"], item["orders"]), reverse=True)
    return {"items": items[:limit]}


def get_monthly_trends(
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, list[dict[str, float | int | str]]]:
    rows = _filter_rows(region=region, category=category, start_date=start_date, end_date=end_date)
    grouped: dict[str, dict[str, float | set[str]]] = defaultdict(lambda: {"revenue": 0.0, "orders": set()})

    for row in rows:
        period = row["order_date"].strftime("%Y-%m")
        grouped[period]["revenue"] += row["sales_amount"]
        grouped[period]["orders"].add(row["order_id"])

    items = [
        {"period": period, "revenue": round(values["revenue"], 2), "orders": len(values["orders"])}
        for period, values in grouped.items()
    ]
    items.sort(key=lambda item: item["period"])
    return {"items": items}


def get_region_breakdown(
    start_date: str | None = None,
    end_date: str | None = None,
) -> dict[str, list[dict[str, float | int | str]]]:
    rows = _filter_rows(start_date=start_date, end_date=end_date)
    grouped: dict[str, dict[str, float | set[str]]] = defaultdict(lambda: {"revenue": 0.0, "orders": set()})

    for row in rows:
        grouped[row["region"]]["revenue"] += row["sales_amount"]
        grouped[row["region"]]["orders"].add(row["order_id"])

    items = [
        {"region": region_name, "revenue": round(values["revenue"], 2), "orders": len(values["orders"])}
        for region_name, values in grouped.items()
    ]
    items.sort(key=lambda item: item["revenue"], reverse=True)
    return {"items": items}
