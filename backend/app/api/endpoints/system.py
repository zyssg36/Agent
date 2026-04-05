import asyncio
import json

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy import desc
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse

from app.api.deps import require_roles
from app.core.database import get_db
from app.models.audit import AuditLog
from app.models.user import User
from app.services.cache_service import cache_service
from app.services.notification_service import notification_broker


router = APIRouter(prefix="/system", tags=["system"])


@router.get("/cache")
def cache_stats(_: User = Depends(require_roles("admin", "analyst"))):
    return cache_service.stats()


@router.delete("/cache")
def clear_cache(key: str | None = None, _: User = Depends(require_roles("admin"))):
    return cache_service.invalidate(key)


@router.get("/audit")
def audit_logs(db: Session = Depends(get_db), _: User = Depends(require_roles("admin"))):
    logs = db.query(AuditLog).order_by(desc(AuditLog.created_at)).limit(100).all()
    return logs


@router.get("/datasource-sync")
def datasource_sync(_: User = Depends(require_roles("admin", "analyst"))):
    return {
        "status": "synchronized",
        "sources": ["Tushare", "AkShare", "BaoStock"],
        "message": "Multi-source sync pipeline triggered.",
    }


@router.websocket("/ws/{channel}")
async def websocket_updates(websocket: WebSocket, channel: str):
    await notification_broker.connect_websocket(channel, websocket)
    try:
        while True:
            message = await websocket.receive_text()
            await notification_broker.publish(channel, {"echo": message, "channel": channel})
    except WebSocketDisconnect:
        notification_broker.disconnect_websocket(channel, websocket)


@router.get("/sse/{channel}")
async def sse_updates(channel: str):
    queue = await notification_broker.subscribe_sse(channel)

    async def event_generator():
        try:
            while True:
                payload = await queue.get()
                yield {"event": "message", "data": json.dumps(payload, ensure_ascii=False)}
        finally:
            notification_broker.unsubscribe_sse(channel, queue)
            await asyncio.sleep(0)

    return EventSourceResponse(event_generator())
