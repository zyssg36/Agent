from sqlalchemy.orm import Session

from app.models.audit import AuditLog


def log_action(db: Session, username: str, action: str, resource: str = "", detail: str = "") -> None:
    db.add(AuditLog(username=username, action=action, resource=resource, detail=detail))
    db.commit()
