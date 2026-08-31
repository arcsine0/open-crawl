from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    clickhouse_host: str = "clickhouse"
    clickhouse_port: int = 8123
    clickhouse_db: str = "seo"
    clickhouse_user: str = "seo"
    clickhouse_password: str = "seo-dev-password"
    commoncrawl_data_dir: str = "/data/commoncrawl"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
