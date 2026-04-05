import json

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.api.router import api_router
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.core.logging import configure_logging
from app.core.security import get_password_hash
from app.models.config import DataSourceConfig, LLMProviderConfig, SystemSetting
from app.models.user import User


settings = get_settings()
configure_logging()
app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(api_router, prefix=settings.api_prefix)


def seed_defaults() -> None:
    db = SessionLocal()
    try:
        admin = db.scalar(select(User).where(User.username == settings.default_admin_username))
        if admin is None:
            db.add(
                User(
                    username=settings.default_admin_username,
                    full_name="System Admin",
                    email="admin@example.com",
                    hashed_password=get_password_hash(settings.default_admin_password),
                    role="admin",
                )
            )
        providers = {
            "OpenAI": ("https://api.openai.com/v1", "OPENAI_API_KEY", [{"name": "gpt-5.4", "strength": "reasoning"}]),
            "DeepSeek": ("https://api.deepseek.com", "DEEPSEEK_API_KEY", [{"name": "deepseek-chat", "strength": "analysis"}]),
            "Qwen": ("https://dashscope.aliyuncs.com", "QWEN_API_KEY", [{"name": "qwen-max", "strength": "cn-finance"}]),
        }
        for name, (endpoint, hint, models) in providers.items():
            row = db.scalar(select(LLMProviderConfig).where(LLMProviderConfig.name == name))
            if row is None:
                db.add(
                    LLMProviderConfig(
                        name=name,
                        endpoint=endpoint,
                        api_key_hint=hint,
                        models_json=json.dumps(models, ensure_ascii=False),
                        enabled=True,
                    )
                )
        sources = {"Tushare": "TUSHARE_TOKEN", "AkShare": "AKSHARE_TOKEN", "BaoStock": "BAOSTOCK_TOKEN"}
        for name, token_name in sources.items():
            row = db.scalar(select(DataSourceConfig).where(DataSourceConfig.name == name))
            if row is None:
                db.add(
                    DataSourceConfig(
                        name=name,
                        category="market",
                        auth_key=token_name,
                        enabled=True,
                        sync_policy="daily",
                    )
                )
        defaults = {
            "reflection_loops": str(settings.reflection_loops),
            "max_debate_rounds": str(settings.max_debate_rounds),
            "loop_consistency_threshold": str(settings.loop_consistency_threshold),
        }
        for key, value in defaults.items():
            existing = db.scalar(select(SystemSetting).where(SystemSetting.setting_key == key))
            if existing is None:
                db.add(SystemSetting(setting_key=key, setting_value=value))
        db.commit()
    finally:
        db.close()


@app.on_event("startup")
def startup_event() -> None:
    Base.metadata.create_all(bind=engine)
    seed_defaults()


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}
