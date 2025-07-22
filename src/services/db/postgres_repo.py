from asyncio import gather
from typing import Sequence, Mapping
from dataclasses import dataclass
from src.sqlc_db.queries import AsyncQuerier
from asyncstdlib.builtins import list as async_list
from datetime import date
from src.domain.shares_document import SharesDocument, DocumentStatus
from sqlalchemy.ext.asyncio import AsyncConnection
from contextlib import asynccontextmanager


@asynccontextmanager
async def querier_context_factory(connection: AsyncConnection):
    """
    Run querier under one transaction.
    """
    async with connection.begin():
        yield AsyncQuerier(connection)


@dataclass(frozen=True)
class PostgresSharesRepo:
    """
    Wrapper around sql queries.

    Deals with data validation and potentially queries coordination
    """

    conn: AsyncConnection

    async def fetch_cube(
        self,
        moment: date,
        fund: str | None = None,
        partner: str | None = None,
        status: DocumentStatus | None = None,
    ) -> Sequence[SharesDocument]:
        """
        Cube style fetching of documents
        """

        async with querier_context_factory(self.conn) as querier:
            async_iter = querier.fetch_cube_documents(
                moment=moment, fund=fund, partner=partner, status=status
            )
            payloads_dict = await async_list(async_iter)

        return [SharesDocument.model_validate(payload) for payload in payloads_dict]

    async def fetch_latest(
        self, moment: date, fund: str | None = None, partner: str | None = None
    ) -> Sequence[SharesDocument]:
        """
        Fetch all documents
        """

        async with querier_context_factory(self.conn) as querier:
            async_iter = querier.latest_document(
                moment=moment, fund=fund, partner=partner
            )
            payloads_dict = await async_list(async_iter)
        return [SharesDocument.model_validate(payload) for payload in payloads_dict]

    async def update_fund_shares(
        self, moment: date, fund: str, shares: Mapping[str, float]
    ) -> None:
        """
        Given a table of total company-shares upsert a document for each partner of the fund
        Non informed shares will default to 0
        """

        async with querier_context_factory(self.conn) as querier:
            fund_config = await async_list(
                querier.fetch_cube_config(fund=None, partner=None, now=None)
            )

            def calc_partner_ratios(partner: str):
                config_companies = {
                    c.company: c.share_ratio
                    for c in fund_config
                    if c.partner == partner
                }

                if len(extra_companies := shares.keys() - config_companies.keys()) > 0:
                    raise ValueError(
                        f"The following companies are not configured: {extra_companies}"
                    )

                return config_companies

            def calc_update_tasks(partner: str):
                ratios = calc_partner_ratios(partner)
                doc_dict = SharesDocument.model_validate(
                    {
                        "header": {
                            "fund": fund,
                            "partner": partner,
                            "moment": moment,
                        },
                        "content": {
                            "company_shares": [
                                {"company": company, "shares": ratios[company] * shares}
                                for company, shares in shares.items()
                                if shares > 0
                            ]
                        },
                    }
                )

                return querier.update_shares(
                    partner=partner,
                    moment=moment,
                    fund=fund,
                    document=doc_dict.model_dump_json(),
                )

            all_partners = {c.partner for c in fund_config}
            update_tasks = [calc_update_tasks(partner) for partner in all_partners]
            await gather(*update_tasks)

        return
