from pydantic import BaseModel


class ProviderConfigIn(BaseModel):
    name: str
    endpoint: str = ""
    api_key_hint: str = ""
    models: list[dict] = []
    enabled: bool = True


class DataSourceConfigIn(BaseModel):
    name: str
    category: str = "market"
    auth_key: str = ""
    enabled: bool = True
    sync_policy: str = "daily"


class SystemSettingIn(BaseModel):
    setting_key: str
    setting_value: str
