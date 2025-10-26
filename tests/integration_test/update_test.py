from operator import itemgetter
from datetime import date

from sqlalchemy.ext.asyncio import AsyncConnection

from src.domain.shares_document import SharesDocument
from src.services.db.postgres_repo import PostgresSharesRepo


async def test_update(
    default_test_connection: AsyncConnection,
    default_repo: PostgresSharesRepo,
    default_moment: date,
    default_funds: list[str],
    default_partners: list[str],
    default_companies: list[str],
):
    """
    Send update. Fetch result and check see if it's what's expected
    """

    repo = PostgresSharesRepo(default_test_connection)

    total_value = 100

    # GENERATE UPDATE DOCS.
    request_updates = [
        SharesDocument.model_validate(
            {
                "header": {
                    "partner": "Total",
                    "fund": fund,
                    "moment": default_moment,
                },
                "content": {
                    "company_shares": [
                        {
                            "company": company,
                            "shares": total_value,
                        }
                        for company in sorted(default_companies)
                    ]
                },
            }
        )
        for fund in default_funds
    ]

    await repo.update_fund_shares(default_moment, request_updates)

    db_docs = await repo.fetch_cube(default_moment)

    def _approx_shares(doc: dict) -> dict:
        return {
            **doc,
            "content": {
                "company_shares": sorted(
                    [
                        {**shares_d, "shares": round(shares_d["shares"], 2)}
                        for shares_d in doc["content"]["company_shares"]
                    ],
                    key=itemgetter("company"),
                )
            },
        }

    db_fund_total = {
        doc.header.fund: _approx_shares(doc.model_dump())
        for doc in db_docs
        if doc.header.partner == "Total"
    }
    request_fund_total = {
        doc.header.fund: _approx_shares(doc.model_dump())
        for doc in request_updates
        if doc.header.partner == "Total"
    }

    # approx DOES NOT SUPPORT NESTED DICTIONARIES
    assert db_fund_total == request_fund_total
