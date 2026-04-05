from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.analysis import AnalysisJob
from app.models.user import User
from app.schemas.analysis import AnalysisResponse
from app.services.report_service import export_markdown


router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{request_id}")
def export_report(
    request_id: str,
    db: Session = Depends(get_db),
    _: User = Depends(get_current_user),
):
    record = db.query(AnalysisJob).filter(AnalysisJob.request_id == request_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Report not found")
    report = AnalysisResponse.model_validate_json(record.result_json)
    path = export_markdown(report)
    return {
        "request_id": request_id,
        "formats": {"markdown": str(path), "word": "planned", "pdf": "planned"},
    }
