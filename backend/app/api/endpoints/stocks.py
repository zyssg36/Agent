from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.analysis import AnalysisJob
from app.models.user import User
from app.schemas.stock import StockDetailResponse
from app.services.market_service import quote, recent_news


router = APIRouter(prefix="/stocks", tags=["stocks"])


@router.get("/{symbol}", response_model=StockDetailResponse)
def stock_detail(
    symbol: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    data = quote(symbol)
    history = (
        db.query(AnalysisJob)
        .filter(AnalysisJob.symbols.like(f"%{symbol}%"))
        .order_by(AnalysisJob.created_at.desc())
        .limit(5)
        .all()
    )
    return StockDetailResponse(
        symbol=symbol,
        name=data["name"],
        price=data["price"],
        change_pct=data["change_pct"],
        market_cap=data["market_cap"],
        pe=data["pe"],
        pb=data["pb"],
        roe=data["roe"],
        sentiment=data["sentiment"],
        news=recent_news(symbol),
        historical_analysis=[
            {"request_id": row.request_id, "question": row.question, "status": row.status}
            for row in history
        ],
    )
