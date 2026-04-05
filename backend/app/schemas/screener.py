from pydantic import BaseModel


class ScreenerRequest(BaseModel):
    market: str = "CN"
    factors: list[str] = ["pe", "roe", "momentum", "volume"]
    top_k: int = 10


class ScreenerResult(BaseModel):
    symbol: str
    name: str
    score: float
    metrics: dict[str, float]
