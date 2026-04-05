from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.models.watchlist import WatchlistGroup, WatchlistItem
from app.schemas.watchlist import WatchlistGroupIn, WatchlistItemIn
from app.services.audit_service import log_action


router = APIRouter(prefix="/watchlists", tags=["watchlists"])


@router.get("")
def list_watchlists(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    groups = db.query(WatchlistGroup).filter(WatchlistGroup.username == current_user.username).all()
    items = db.query(WatchlistItem).all()
    return [
        {
            "id": group.id,
            "name": group.name,
            "items": [
                {"id": item.id, "symbol": item.symbol, "note": item.note}
                for item in items
                if item.group_id == group.id
            ],
        }
        for group in groups
    ]


@router.post("/groups")
def create_group(
    payload: WatchlistGroupIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    group = WatchlistGroup(username=current_user.username, name=payload.name)
    db.add(group)
    db.commit()
    db.refresh(group)
    log_action(db, current_user.username, "watchlist.group.create", "watchlist", payload.name)
    return group


@router.post("/items")
def create_item(
    payload: WatchlistItemIn,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    item = WatchlistItem(group_id=payload.group_id, symbol=payload.symbol, note=payload.note)
    db.add(item)
    db.commit()
    db.refresh(item)
    log_action(db, current_user.username, "watchlist.item.create", "watchlist", payload.symbol)
    return item
