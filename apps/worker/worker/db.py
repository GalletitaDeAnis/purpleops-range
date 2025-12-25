from sqlmodel import SQLModel, create_engine, Session
from tenacity import retry, stop_after_attempt, wait_fixed
from worker.config import settings

connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(settings.database_url, echo=False, pool_pre_ping=True, connect_args=connect_args)

@retry(stop=stop_after_attempt(30), wait=wait_fixed(1))
def init_db() -> None:
    from worker import models  # noqa: F401
    SQLModel.metadata.create_all(engine)

def get_session() -> Session:
    return Session(engine)
