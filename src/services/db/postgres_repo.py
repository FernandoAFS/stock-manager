from asyncio import gather
from contextlib import asynccontextmanager
from dataclasses import dataclass
from datetime import date
from typing import Sequence, Iterable
from operator import itemgetter

from asyncstdlib.builtins import list as async_list
from sqlalchemy.ext.asyncio import AsyncConnection

from src.domain.shares_document import DocumentStatus, SharesDocument
from src.sqlc_db.queries import AsyncQuerier, FetchCubeConfigRow


@asynccontextmanager
async def querier_context_factory(connection: AsyncConnection):
    """
    Run querier under one transaction.
    """
    async with connection.begin():
        yield AsyncQuerier(connection)


def _aggregate_shares(docs: Sequence[SharesDocument]) -> Iterable[SharesDocument]:
    "Take shares one and return 'Total' scenario"

    unique_fund = {doc.header.fund for doc in docs}
    for fund in unique_fund:
        fund_docs = [doc for doc in docs if doc.header.fund == fund]
        fund_doc_dict = fund_docs[0].model_dump()
        share_table = (
            (
                company,
                sum(
                    entry.shares
                    for doc in fund_docs
                    for entry in doc.content.company_shares
                    if entry.company == company
                ),
            )
            for company in {
                entry.company
                for doc in fund_docs
                for entry in doc.content.company_shares
            }
        )

        yield SharesDocument.model_validate(
            {
                **fund_doc_dict,
                "header": {
                    **fund_doc_dict["header"],
                    "partner": "Total",
                },
                "content": {
                    **fund_doc_dict["content"],
                    "company_shares": [
                        {
                            "company": company,
                            "shares": shares,
                        }
                        for company, shares in share_table
                    ],
                },
            }
        )


def _create_initial_documents(
    all_configs: Sequence[FetchCubeConfigRow], moment: date
) -> Iterable[SharesDocument]:
    "Generate documents given a config."
    unique_partner_funds = {(cfg.partner, cfg.fund) for cfg in all_configs}

    yield from (
        SharesDocument.model_validate(
            {
                "header": {
                    "partner": partner,
                    "fund": fund,
                    "moment": moment,
                },
                "content": {
                    "company_shares": [
                        {
                            "company": cfg.company,
                            "shares": 0,
                        }
                        for cfg in all_configs
                        if cfg.partner == partner
                        if cfg.fund == fund
                    ]
                },
            }
        )
        for partner, fund in unique_partner_funds
    )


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
        - Fetches and validates shares if available
        - Generates initial shares if not.
        - Calculates aggreagation of totals
        """

        async with querier_context_factory(self.conn) as querier:
            try:
                payloads_dict = await async_list(
                    querier.fetch_cube_documents(
                        moment=moment, fund=fund, partner=partner, status=status
                    )
                )
            except:
                breakpoint()
                raise
            payloads_models = [
                SharesDocument.model_validate(
                    {
                        **payload,
                        "content": {
                            "company_shares": [
                                shares
                                for shares in sorted(
                                    payload["content"]["company_shares"],
                                    key=itemgetter("company"),
                                )
                            ]
                        },
                    }
                )
                for payload in payloads_dict
            ]

        # RETURN EXISTING DATABASE STATE IF THERE IS SOMETHING TO FETCH
        if len(payloads_dict) > 0:
            total_documents = _aggregate_shares(payloads_models)
            return [
                *payloads_models,
                *total_documents,
            ]

        # IF NOT FETCH THE CONFIGURATION AND RETURN FROM THERE.
        async with querier_context_factory(self.conn) as querier:
            all_configs = await async_list(
                querier.fetch_cube_config(now=moment, fund=fund, partner=partner)
            )

        partner_documents = list(_create_initial_documents(all_configs, moment))
        total_documents = _aggregate_shares(partner_documents)

        return [
            *total_documents,
            *partner_documents,
        ]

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
        self, moment: date, update_docs: Sequence[SharesDocument]
    ) -> None:
        """
        Given a table of total company-shares upsert a document for each partner of the fund
        """

        async with querier_context_factory(self.conn) as querier:
            fund_configs = await async_list(
                querier.fetch_cube_config(fund=None, partner=None, now=moment)
            )

        config_funds = {fund_config.fund for fund_config in fund_configs}

        fund_partners = {
            fund: [cfg.partner for cfg in fund_configs] for fund in config_funds
        }

        fund_partner_ratio = {
            (cfg.fund, cfg.partner, cfg.company): cfg.share_ratio / 100
            for cfg in fund_configs
        }

        partner_docs = [
            SharesDocument.model_validate(
                {
                    "header": {
                        "fund": doc.header.fund,
                        "partner": partner,
                        "moment": moment,
                    },
                    "content": {
                        "company_shares": [
                            {
                                "company": record.company,
                                "shares": fund_partner_ratio[
                                    doc.header.fund, partner, record.company
                                ]
                                * record.shares,
                            }
                            for record in doc.content.company_shares
                        ]
                    },
                }
            )
            for doc in update_docs
            for partner in fund_partners[doc.header.fund]
        ]

        async with querier_context_factory(self.conn) as querier:
            updates_tasks = [
                querier.update_shares(
                    partner=doc.header.partner,
                    moment=moment,
                    fund=doc.header.fund,
                    document=doc.model_dump_json(),
                )
                for doc in partner_docs
            ]
            await gather(*updates_tasks)

        return
