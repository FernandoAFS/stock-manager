import asyncio
import random
from datetime import date, timedelta

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from src.services.db.postgres_repo import PostgresSharesRepo
from src.sqlc_db.queries import AsyncQuerier, InsertPartnerConfigParams
from src.api.main import app
from httpx import ASGITransport, AsyncClient


random.seed(10)


@pytest.fixture(scope="session")
def default_moment():
    return date.fromisoformat("2025-07-15")


@pytest.fixture(scope="session")
def default_funds():
    return [
        "Fund 1",
        "Fund 2",
        "Fund 3",
    ]


@pytest.fixture(scope="session")
def default_partners():
    return [
        "Partner 1",
        "Partner 2",
    ]


@pytest.fixture(scope="session")
def default_companies():
    return [
        "AAPL",
        "AMZN",
        "MSFT",
    ]


@pytest.fixture(scope="session")
def default_shares_config(
    default_partners: list[str], default_companies: list[str], default_funds: list[str]
):
    """
    Calculate predictable random shares.
    They allways add up to 100 for a given fund and company.
    """

    def calc_partners_shares():
        rand_in = [random.random() for _ in default_partners]
        total_ = sum(rand_in)
        oneh = [ratio / total_ * 100 for ratio in rand_in]
        return zip(default_partners, oneh)

    return [
        (fund, company, partner, share)
        for fund in default_funds
        for company in default_companies
        for (partner, share) in calc_partners_shares()
    ]


@pytest_asyncio.fixture(scope="session")  # type: ignore
async def default_pg_engine():
    """
    Provide a session wide engine. Dispose before leaving.
    """
    engine = create_async_engine(
        "postgresql+asyncpg://postgres:postgres@localhost/postgres"
    )
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture()  # type: ignore
async def default_test_connection(
    default_pg_engine: AsyncEngine,
    default_moment: date,
    default_partners: list[str],
    default_companies: list[str],
    default_funds: list[str],
    default_shares_config: list[tuple[str, str, str, float]],
):
    """
    Provide querier, setup default test data and truncate documents after finishing.
    """

    async with default_pg_engine.connect() as connection:
        querier = AsyncQuerier(connection)

        async with connection.begin():
            partner_fund_tasks = [
                querier.insert_partner_fund(
                    partner=partner,
                    fund=fund,
                )
                for fund in default_funds
                for partner in default_partners
            ]

            company_fund_tasks = [
                querier.insert_fund_company(fund=fund, company=company)
                for fund in default_funds
                for company in default_companies
            ]
            await asyncio.gather(*partner_fund_tasks, *company_fund_tasks)

            config_shares_tasks = [
                querier.insert_partner_config(
                    arg=InsertPartnerConfigParams.model_validate(
                        {
                            "valid_from": default_moment - timedelta(days=1),
                            "company": company,
                            "fund": fund,
                            "partner": partner,
                            "share_ratio": share,
                        }
                    )
                )
                for (fund, company, partner, share) in default_shares_config
            ]
            await asyncio.gather(*config_shares_tasks)

        yield connection

        async with connection.begin():
            await querier.truncate_documents()


@pytest_asyncio.fixture()  # type: ignore
async def default_repo(default_test_connection):
    """
    Wapper around querier for repo.
    """
    return PostgresSharesRepo(default_test_connection)


@pytest_asyncio.fixture(scope="session")  # type: ignore
async def test_client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as ac:
        yield ac
