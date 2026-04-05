from pydantic import BaseModel


class StockDetailResponse(BaseModel):
    symbol: str
    name: str
    price: float
    change_pct: float
    market_cap: float
    pe: float
    pb: float
    roe: float
    sentiment: float
    news: list[str]
    historical_analysis: list[dict]
