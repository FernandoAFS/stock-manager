from sqlalchemy.ext.asyncio.engine import AsyncEngine
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncConnection, create_async_engine

from src.api.dependencies.config import settings
from src.services.db.postgres_repo import PostgresSharesRepo


async def calc_async_engine():
    return create_async_engine(str(settings.db.url))


AsyncEngineDependency = Annotated[AsyncEngine, Depends(calc_async_engine)]


async def calc_session_connection(engine: AsyncEngineDependency):
    async with engine.connect() as conn:
        yield conn


AsyncConnectionDependency = Annotated[AsyncConnection, Depends(calc_session_connection)]


def calc_shares_repo(conn: AsyncConnectionDependency):
    return PostgresSharesRepo(conn)


PostgresShareRepoDependency = Annotated[PostgresSharesRepo, Depends(calc_shares_repo)]
