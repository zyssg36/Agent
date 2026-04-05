import hashlib
import json

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.analysis import AnalysisJob
from app.models.user import User
from app.schemas.analysis import AnalysisRequest, AnalysisResponse
from app.services.agent_service import agent_orchestrator
from app.services.audit_service import log_action
from app.services.cache_service import cache_service


router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("/run", response_model=AnalysisResponse)
async def run_analysis(
    payload: AnalysisRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    cache_key = hashlib.md5(
        f"analysis-v2::{','.join(payload.symbols)}::{payload.question}::{payload.use_external_search}".encode("utf-8")
    ).hexdigest()
    cached, level = cache_service.get(cache_key)
    if cached:
        log_action(
            db,
            current_user.username,
            "analysis.cache.hit",
            "analysis",
            f"level={level};symbols={payload.symbols}",
        )
        return AnalysisResponse.model_validate(cached)
    report = await agent_orchestrator.analyze(
        payload.symbols,
        payload.question,
        use_external_search=payload.use_external_search,
    )
    db.add(
        AnalysisJob(
            request_id=report.request_id,
            username=current_user.username,
            symbols=",".join(payload.symbols),
            question=payload.question,
            status=report.status,
            result_json=report.model_dump_json(),
        )
    )
    db.commit()
    cache_service.set(cache_key, report.model_dump(mode="json"), ttl=900)
    log_action(db, current_user.username, "analysis.run", "analysis", f"symbols={payload.symbols}")
    return report


@router.get("/history")
def history(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rows = (
        db.query(AnalysisJob)
        .filter(AnalysisJob.username == current_user.username)
        .order_by(AnalysisJob.created_at.desc())
        .all()
    )
    return [
        {
            "request_id": row.request_id,
            "symbols": row.symbols.split(","),
            "question": row.question,
            "status": row.status,
            "result": json.loads(row.result_json),
            "created_at": row.created_at,
        }
        for row in rows
    ]
