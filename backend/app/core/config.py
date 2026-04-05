from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    app_name: str = "Agentic Securities Intelligence Platform"
    api_prefix: str = "/api/v1"
    secret_key: str = Field(default="change-me-in-env", alias="SECRET_KEY")
    access_token_expire_minutes: int = 60 * 24
    algorithm: str = "HS256"
    mysql_url: str = Field(default="sqlite:///./agent_platform.db", alias="MYSQL_URL")
    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    mongo_url: str = Field(default="mongodb://localhost:27017", alias="MONGO_URL")
    chroma_host: str = Field(default="localhost", alias="CHROMA_HOST")
    chroma_port: int = Field(default=8001, alias="CHROMA_PORT")
    tushare_token: str = Field(default="", alias="TUSHARE_TOKEN")
    akshare_token: str = Field(default="", alias="AKSHARE_TOKEN")
    baostock_token: str = Field(default="", alias="BAOSTOCK_TOKEN")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    moonshot_api_key: str = Field(default="", alias="MOONSHOT_API_KEY")
    deepseek_api_key: str = Field(default="", alias="DEEPSEEK_API_KEY")
    qwen_api_key: str = Field(default="", alias="QWEN_API_KEY")
    default_admin_username: str = "admin"
    default_admin_password: str = "Admin123!"
    frontend_origin: str = "http://localhost:5173"
    reflection_loops: int = 2
    max_debate_rounds: int = 2
    loop_consistency_threshold: float = 0.08
    report_export_dir: str = str(ROOT_DIR / "exports")
    cache_dir: str = str(ROOT_DIR / ".cache")

    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    Path(settings.report_export_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.cache_dir).mkdir(parents=True, exist_ok=True)
    return settings
