from typing import Literal
from pydantic import BaseModel
from datetime import date

type DocumentStatus = Literal["Updated", "Sent"]


class SharesDocument(BaseModel):
    """
    Document for each partner/fund
    """

    class SharesDocumentHeader(BaseModel):
        partner: str
        fund: str
        moment: date

    class SharesDocumentContent(BaseModel):
        class SharesTuple(BaseModel):
            company: str
            shares: float

        company_shares: list[SharesTuple]

    header: SharesDocumentHeader
    content: SharesDocumentContent
