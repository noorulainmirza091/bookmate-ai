from sqlmodel import SQLModel, create_engine, Session
from .config import settings

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, echo=False, connect_args=connect_args)

def init_db():
    SQLModel.metadata.create_all(engine)
    from . import models
    from .seed import seed_demo
    with Session(engine) as session:
        seed_demo(session)

def get_session():
    with Session(engine) as session:
        yield session
