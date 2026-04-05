from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import require_roles
from app.core.database import get_db
from app.models.user import User
from app.schemas.user import UserOut, UserRoleUpdate
from app.services.audit_service import log_action


router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserOut])
def list_users(db: Session = Depends(get_db), _: User = Depends(require_roles("admin"))):
    return db.scalars(select(User).order_by(User.created_at.desc())).all()


@router.put("/{username}", response_model=UserOut)
def update_user_role(
    username: str,
    payload: UserRoleUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    user = db.scalar(select(User).where(User.username == username))
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.role = payload.role
    user.is_active = payload.is_active
    db.commit()
    db.refresh(user)
    log_action(db, admin.username, "user.role.update", "user", f"{username}->{payload.role}")
    return user
