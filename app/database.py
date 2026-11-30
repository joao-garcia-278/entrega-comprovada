import os
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings


class Base(DeclarativeBase):
    pass


def _criar_engine(url: str):
    if url.startswith("sqlite:///"):
        caminho = url.replace("sqlite:///", "", 1)
        pasta = os.path.dirname(caminho)
        if pasta:
            os.makedirs(pasta, exist_ok=True)
    return create_engine(url, connect_args={"check_same_thread": False} if url.startswith("sqlite") else {})


engine = _criar_engine(settings.database_url)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def agora() -> datetime:
    """Horário atual em UTC, sem fuso (é assim que gravamos no banco)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def para_utc(dt: datetime) -> datetime:
    """Converte qualquer datetime para UTC sem fuso."""
    if dt.tzinfo is None:
        return dt
    return dt.astimezone(timezone.utc).replace(tzinfo=None)
