import json

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.database import get_db
from app.models.config import DataSourceConfig, LLMProviderConfig, SystemSetting
from app.models.user import User
from app.schemas.config import DataSourceConfigIn, ProviderConfigIn, SystemSettingIn
from app.services.audit_service import log_action


router = APIRouter(prefix="/config", tags=["config"])


@router.get("/overview")
def overview(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    providers = db.scalars(select(LLMProviderConfig)).all()
    data_sources = db.scalars(select(DataSourceConfig)).all()
    settings = db.scalars(select(SystemSetting)).all()
    return {
        "providers": providers,
        "data_sources": data_sources,
        "system_settings": settings,
    }


@router.post("/providers")
def upsert_provider(
    payload: ProviderConfigIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    record = db.scalar(select(LLMProviderConfig).where(LLMProviderConfig.name == payload.name))
    if record is None:
        record = LLMProviderConfig(name=payload.name)
        db.add(record)
    record.endpoint = payload.endpoint
    record.api_key_hint = payload.api_key_hint
    record.models_json = json.dumps(payload.models, ensure_ascii=False)
    record.enabled = payload.enabled
    db.commit()
    log_action(db, admin.username, "config.provider.upsert", "config", payload.name)
    return {"success": True}


@router.post("/datasources")
def upsert_datasource(
    payload: DataSourceConfigIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    record = db.scalar(select(DataSourceConfig).where(DataSourceConfig.name == payload.name))
    if record is None:
        record = DataSourceConfig(name=payload.name)
        db.add(record)
    record.category = payload.category
    record.auth_key = payload.auth_key
    record.enabled = payload.enabled
    record.sync_policy = payload.sync_policy
    db.commit()
    log_action(db, admin.username, "config.datasource.upsert", "config", payload.name)
    return {"success": True}


@router.post("/settings")
def upsert_setting(
    payload: SystemSettingIn,
    db: Session = Depends(get_db),
    admin: User = Depends(require_roles("admin")),
):
    record = db.scalar(select(SystemSetting).where(SystemSetting.setting_key == payload.setting_key))
    if record is None:
        record = SystemSetting(setting_key=payload.setting_key)
        db.add(record)
    record.setting_value = payload.setting_value
    db.commit()
    log_action(db, admin.username, "config.setting.upsert", "config", payload.setting_key)
    return {"success": True}
