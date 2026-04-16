from datetime import date

from pydantic import BaseModel


class KPIResponse(BaseModel):
    total_orders: int
    total_revenue: float
    average_order_value: float
    active_regions: int
    average_discount: float


class TopCategoryItem(BaseModel):
    category: str
    revenue: float
    orders: int
    average_quantity: float


class TopAnalyticsResponse(BaseModel):
    items: list[TopCategoryItem]


class TrendItem(BaseModel):
    period: str
    revenue: float
    orders: int


class TrendResponse(BaseModel):
    items: list[TrendItem]


class DataRecord(BaseModel):
    order_id: str
    order_date: date
    customer_id: str
    region: str
    category: str
    sub_category: str
    product_name: str
    quantity: int
    unit_price: float
    discount: float
    sales_amount: float
    normalized_sales: float
    shipping_days: int
    payment_method: str


class DataResponse(BaseModel):
    total: int
    items: list[DataRecord]


class RealtimeCryptoAsset(BaseModel):
    usd: float | None


class RealtimeCryptoResponse(BaseModel):
    bitcoin: RealtimeCryptoAsset
    ethereum: RealtimeCryptoAsset
    timestamp: str
    message: str | None = None

