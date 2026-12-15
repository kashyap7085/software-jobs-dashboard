from functools import lru_cache
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings come from environment variables (prefix SJ_) or a local .env file."""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="SJ_", extra="ignore")

    raw_dir: Path = Path("data/raw")
    raw_data_path: Path = Path("data/raw/software_jobs_raw.csv")
    clean_data_path: Path = Path("data/clean/jobs_clean.csv")
    log_level: str = "INFO"

    db_host: str = "127.0.0.1"
    db_port: int = 5432
    db_name: str = "software_jobs"
    db_user: str = "jobs_loader"
    db_password: SecretStr = SecretStr("")


@lru_cache
def get_settings() -> Settings:
    return Settings()