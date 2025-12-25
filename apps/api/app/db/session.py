from sqlmodel import SQLModel, create_engine, Session
from app.core.config import settings
from tenacity import retry, stop_after_attempt, wait_fixed

connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(settings.database_url, echo=False, pool_pre_ping=True, connect_args=connect_args)

@retry(stop=stop_after_attempt(30), wait=wait_fixed(1))
def init_db() -> None:
    # Import models so SQLModel can register them
    from app.db import models  # noqa: F401
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
