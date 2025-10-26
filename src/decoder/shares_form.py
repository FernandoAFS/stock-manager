from datetime import date
from typing import Sequence
from src.domain.shares_document import SharesDocument
from starlette.datastructures import FormData

from src.api.dependencies.etags import calc_obj_etag


def documents_to_form_etag(documents: Sequence[SharesDocument]) -> str:
    "Given a sequence of documents calculate corresponding form etag"

    sorted_stocks_table = sorted(
        (doc.header.fund, record.company, record.shares)
        for doc in documents
        for record in doc.content.company_shares
        if doc.header.partner == "Total"
    )

    return calc_obj_etag(sorted_stocks_table)


def shares_form_to_documents(
    form_data: FormData, moment: date
) -> Sequence[SharesDocument]:
    "Given raw form data calculate series of total documents"

    fund_company_value = [
        (*k.split("_"), v if v != "" else "0.0") for k, v in form_data.items()
    ]
    all_funds: set[str] = {fund for fund, _, _ in fund_company_value}  # type: ignore

    return [
        SharesDocument.model_validate(
            {
                "header": {
                    "partner": "Total",
                    "fund": fund,
                    "moment": moment,
                },
                "content": {
                    "company_shares": [
                        {
                            "company": company,
                            "shares": value,
                        }
                        for fund_, company, value in fund_company_value
                        if fund_ == fund
                    ]
                },
            }
        )
        for fund in sorted(all_funds)
    ]
