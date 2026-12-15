from sqlalchemy import create_engine
from sqlalchemy.engine import URL, Engine

from software_jobs.config import Settings


def make_engine(settings: Settings) -> Engine:
    """Build an engine. The password is passed as a URL component, never pasted into a string."""
    password = settings.db_password.get_secret_value()
    if not password:
        raise RuntimeError("SJ_DB_PASSWORD is not set. Add it to .env.")
    url = URL.create(
        drivername="postgresql+psycopg",
        username=settings.db_user,
        password=password,
        host=settings.db_host,
        port=settings.db_port,
        database=settings.db_name,
    )
    return create_engine(url, pool_pre_ping=True)