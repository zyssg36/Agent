from datetime import datetime

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.trading import Position, TradeOrder
from app.models.user import User
from app.schemas.trading import TradeOrderIn, TradeOrderOut
from app.services.audit_service import log_action


router = APIRouter(prefix="/trading", tags=["trading"])


@router.get("/portfolio")
def portfolio(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    positions = db.scalars(select(Position).where(Position.username == current_user.username)).all()
    orders = (
        db.query(TradeOrder)
        .filter(TradeOrder.username == current_user.username)
        .order_by(TradeOrder.created_at.desc())
        .limit(20)
        .all()
    )
    return {"positions": positions, "orders": orders, "cash": 1_000_000}


@router.post("/orders", response_model=TradeOrderOut)
def place_order(
    payload: TradeOrderIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    order = TradeOrder(
        username=current_user.username,
        symbol=payload.symbol,
        side=payload.side.lower(),
        quantity=payload.quantity,
        price=payload.price,
    )
    position = db.scalar(
        select(Position).where(
            Position.username == current_user.username,
            Position.symbol == payload.symbol,
        )
    )
    if position is None:
        position = Position(username=current_user.username, symbol=payload.symbol, quantity=0, average_cost=0)
        db.add(position)
        db.flush()
    if payload.side.lower() == "buy":
        total_cost = position.average_cost * position.quantity + payload.quantity * payload.price
        position.quantity += payload.quantity
        position.average_cost = total_cost / max(position.quantity, 1)
    else:
        position.quantity = max(0, position.quantity - payload.quantity)
    position.updated_at = datetime.utcnow()
    db.add(order)
    db.commit()
    db.refresh(order)
    log_action(db, current_user.username, "trading.order.create", "trading", payload.symbol)
    return order
