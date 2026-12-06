from sqlalchemy import create_engine, event
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import sessionmaker

from app.models.entities import Base, Category
from app.schemas.tickets import CategoryCode


def build_database(url: str):
    if not url.startswith("sqlite:"):
        raise ValueError("This local demo requires SQLite.")
    engine = create_engine(url, hide_parameters=True, connect_args={"check_same_thread": False, "timeout": 5})

    @event.listens_for(engine, "connect")
    def enable_fk(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    return engine, sessionmaker(bind=engine, expire_on_commit=False)


def initialize(engine):
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        for code in CategoryCode:
            connection.execute(insert(Category).values(code=code.value, name=code.value.title()).on_conflict_do_nothing(index_elements=["code"]))
