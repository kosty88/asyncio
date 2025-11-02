import os

from sqlalchemy import Integer, String
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, mapped_column

POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "secret")
POSTGRES_USER = os.getenv("POSTGRES_USER", "swapi")
POSTGRES_DB = os.getenv("POSTGRES_DB", "swapi")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5431")

PG_DSN = (
    f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
    f"{POSTGRES_HOST}:{POSTGRES_PORT}/"
    f"{POSTGRES_DB}"
)

engine = create_async_engine(PG_DSN)
DbSession = async_sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase, AsyncAttrs):
    pass


class SwapiPeople(Base):
    __tablename__ = "swapi_people"

    id = mapped_column(Integer, primary_key=True)
    birth_year = mapped_column(String, nullable=True)
    eye_color = mapped_column(String, nullable=True)
    gender = mapped_column(String, nullable=True)
    hair_color = mapped_column(String, nullable=True)
    homeworld = mapped_column(String, nullable=True)
    mass = mapped_column(String, nullable=True)
    name = mapped_column(String, nullable=False)
    skin_color = mapped_column(String, nullable=True)
    height = mapped_column(String, nullable=True)

    def __repr__(self):
        return f"<SwapiPeople(id={self.id}, name='{self.name}')>"


async def init_orm():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_orm():
    await engine.dispose()
