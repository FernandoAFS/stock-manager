# from src.sqlc_db.queries import AsyncQuerier
from datetime import date
from src.services.db.postgres_repo import PostgresSharesRepo
from sqlalchemy.ext.asyncio import AsyncConnection
from src.sqlc_db.queries import AsyncQuerier
from asyncstdlib.builtins import list as async_list
from math import isclose


async def test_update(
    default_test_connection: AsyncConnection,
    default_repo: PostgresSharesRepo,
    default_moment: date,
    default_funds: list[str],
    default_partners: list[str],
    default_companies: list[str],
):
    """
    Test that the
    """
    value = 20
    total_shares_request = {company: value for company in default_companies}
    partners_set = set(default_partners)
    companies_set = set(default_companies)

    querier = AsyncQuerier(default_test_connection)

    async with default_test_connection.begin():
        config_async_iter = querier.fetch_cube_config(
            now=None,
            partner=None,
            fund=None,
        )
        shares_config_l = await async_list(config_async_iter)

    shares_config = {
        (config.fund, config.partner, config.company): config.share_ratio
        for config in shares_config_l
    }
    print(shares_config_l)

    for fund in default_funds:
        await default_repo.update_fund_shares(
            default_moment, fund, total_shares_request
        )

        results = await default_repo.fetch_cube(
            moment=default_moment,
            fund=fund,
        )

        result_parents = {result.header.partner for result in results}
        assert partners_set == result_parents
        # assert {'Updated'} == {result.header.status for result in results}
        assert {default_moment} == {result.header.moment for result in results}
        assert {fund} == {result.header.fund for result in results}

        for result in results:
            partner = result.header.partner
            result_companies_set = {
                record.company for record in result.content.company_shares
            }
            assert result_companies_set == companies_set

            for record in result.content.company_shares:
                assert isclose(
                    shares_config[(fund, partner, record.company)] * value,
                    record.shares,
                )
