from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TradeOrderIn(BaseModel):
    symbol: str
    side: str
    quantity: float
    price: float


class TradeOrderOut(BaseModel):
    id: int
    symbol: str
    side: str
    quantity: float
    price: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
