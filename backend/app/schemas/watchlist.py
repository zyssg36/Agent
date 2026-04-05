from pydantic import BaseModel


class WatchlistGroupIn(BaseModel):
    name: str


class WatchlistItemIn(BaseModel):
    group_id: int
    symbol: str
    note: str = ""
