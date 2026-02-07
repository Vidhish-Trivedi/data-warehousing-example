from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from app.config import settings

def get_engine() -> Engine:
    url = (
        f"postgresql+psycopg://{settings.postgres_user}:{settings.postgres_password}"
        f"@{settings.postgres_host}:{settings.postgres_port}/{settings.postgres_db}"
    )
    return create_engine(url, pool_pre_ping=True)
