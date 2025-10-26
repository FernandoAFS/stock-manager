from asyncio import gather
from datetime import date

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from src.api.dependencies.db import PostgresShareRepoDependency
from src.api.dependencies.etags import (
    CheckMidAirCollision,
    IfModifiedResponse,
)
from src.api.dependencies.templates import ComponentsTemplates
from src.decoder.shares_form import documents_to_form_etag, shares_form_to_documents
from src.api.dependencies.config import settings

router = APIRouter(
    tags=["components"],
)


@router.get("/update_shares", response_class=HTMLResponse)
async def get_update_shares(
    templates: ComponentsTemplates,
    repo: PostgresShareRepoDependency,
    editable: bool = False,
):
    """
    Fetch form for sending editing.
    Will include current if-match header.
    """

    now_ = date.today()
    documents = await repo.fetch_cube(moment=now_)
    etag = documents_to_form_etag(documents)

    html_body = templates.editing_form(documents=documents, if_match=etag)
    return HTMLResponse(html_body, status_code=200, headers={"Etag": etag})


@router.post("/update_shares", response_class=HTMLResponse)
async def post_update_shares(
    request: Request,
    repo: PostgresShareRepoDependency,
    templates: ComponentsTemplates,
    mid_air_collision: CheckMidAirCollision,
):
    """
    Post form results over shares.
    Checks for if-match and redirects (303) back to pooling
    """
    now_ = date.today()
    [form_data, documents] = await gather(
        request.form(),
        repo.fetch_cube(moment=now_),
    )

    calc_etag = documents_to_form_etag(documents)

    if (mac_error := mid_air_collision(calc_etag)) is not None:
        # TODO: Provide form for double check instead of just an error.
        raise mac_error

    documents_to_update = shares_form_to_documents(form_data, now_)
    await repo.update_fund_shares(now_, documents_to_update)

    return HTMLResponse(
        status_code=303, headers={"Location": "/components/shares_pooling"}
    )


@router.get("/shares_pooling", response_class=HTMLResponse)
async def pooling_form(
    if_modified_response: IfModifiedResponse,
    repo: PostgresShareRepoDependency,
    templates: ComponentsTemplates,
):
    """
    Fetch form for shares.
    """
    now_ = date.today()
    documents = await repo.fetch_cube(moment=now_)

    html_body = templates.pooling_form(
        pooling_frequency=f"{settings.frontend.pooling_rate}s",
        documents=documents,
    )
    return if_modified_response(html_body)
