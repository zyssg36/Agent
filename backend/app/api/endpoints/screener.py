from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.screener import ScreenerRequest, ScreenerResult
from app.services.market_service import quote


router = APIRouter(prefix="/screener", tags=["screener"])


@router.post("/run", response_model=list[ScreenerResult])
def run_screener(payload: ScreenerRequest, _: User = Depends(get_current_user)):
    sample_symbols = ["600519.SH", "000001.SZ", "300750.SZ", "601318.SH", "688981.SH"]
    results = []
    for symbol in sample_symbols:
        data = quote(symbol)
        score = round(data["roe"] * 0.35 - data["pe"] * 0.15 + data["momentum"] * 25 + data["sentiment"] * 10, 2)
        results.append(
            ScreenerResult(
                symbol=symbol,
                name=data["name"],
                score=score,
                metrics={
                    "pe": data["pe"],
                    "roe": data["roe"],
                    "momentum": data["momentum"],
                    "volume_ratio": data["volume_ratio"],
                },
            )
        )
    return sorted(results, key=lambda item: item.score, reverse=True)[: payload.top_k]
