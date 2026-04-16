from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import DataResponse, KPIResponse, TopAnalyticsResponse, TrendResponse
from app.services.analytics import get_kpis, get_monthly_trends, get_region_breakdown, get_top_categories
from app.services.data_loader import get_available_date_range, get_filter_options, get_filtered_data, refresh_dataset_cache

router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/meta")
def metadata() -> dict[str, dict[str, list[str]] | dict[str, str]]:
    return {
        "filters": get_filter_options(),
        "date_range": get_available_date_range(),
    }


@router.post("/refresh")
def refresh_data() -> dict[str, str]:
    refresh_dataset_cache()
    return {"message": "Dataset cache refreshed"}


@router.get("/kpis", response_model=KPIResponse)
def kpis(
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
):
    return get_kpis(region=region, category=category, start_date=start_date, end_date=end_date)


@router.get("/analytics/top", response_model=TopAnalyticsResponse)
def analytics_top(
    region: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = Query(default=10, ge=1, le=20),
):
    return get_top_categories(region=region, start_date=start_date, end_date=end_date, limit=limit)


@router.get("/analytics/trends", response_model=TrendResponse)
def analytics_trends(
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
):
    return get_monthly_trends(region=region, category=category, start_date=start_date, end_date=end_date)


@router.get("/analytics/regions")
def analytics_regions(
    start_date: str | None = None,
    end_date: str | None = None,
):
    return get_region_breakdown(start_date=start_date, end_date=end_date)


@router.get("/data", response_model=DataResponse)
def data(
    region: str | None = None,
    category: str | None = None,
    start_date: str | None = None,
    end_date: str | None = None,
    limit: int = Query(default=100, ge=1, le=500),
):
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=400, detail="start_date must be before or equal to end_date")

    total, items = get_filtered_data(
        region=region,
        category=category,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
    )
    return {"total": total, "items": items}

