from pydantic import BaseModel, PostgresDsn, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class FrontendSettings(BaseModel):
    pooling_rate: int = Field(gt=0)  # type: ignore


class DbSettings(BaseModel):
    url: PostgresDsn


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="STOCK_MANAGER_",
        env_nested_delimiter="__",
    )

    db: DbSettings
    frontend: FrontendSettings
