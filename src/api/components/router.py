from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from src.api.dependencies.etags import (
    IfModifiedResponse,
    calc_obj_etag,
    CheckMidAirCollision,
)
from src.api.dependencies.templates import ComponentsTemplates
from src.mock.mock_table import mock_table_data

router = APIRouter(
    tags=["components"],
)


@router.get("/update_shares", response_class=HTMLResponse)
async def get_update_shares(
    templates: ComponentsTemplates,
    editable: bool = False,
):
    """
    Fetch form for shares.
    """
    table_data = mock_table_data()
    stocks_data = table_data["stocks_table"]
    sorted_stocks_table = sorted(
        (fund, company, v)
        for (fund, company, partner), v in stocks_data.items()
        if partner == "Total"
    )
    etag = calc_obj_etag(sorted_stocks_table)

    html_body = templates.editing_form(if_match=etag, **table_data)
    return HTMLResponse(html_body, status_code=200, headers={"Etag": etag})


@router.post("/update_shares", response_class=HTMLResponse)
async def post_update_shares(
    request: Request,
    templates: ComponentsTemplates,
    mid_air_collision: CheckMidAirCollision,
):
    """
    Fetch form for shares.
    """
    # form_data = await request.form()

    # CHECK FOR MID-AIR-COLLISION
    # TODO: UPDATE TO FETCH THIS INFORMATION FROM THE DB.
    table_data = mock_table_data()
    stocks_data = table_data["stocks_table"]

    sorted_stocks_table = sorted(
        (fund, company, v)
        for (fund, company, partner), v in stocks_data.items()
        if partner == "Total"
    )

    calc_etag = calc_obj_etag(sorted_stocks_table)

    if (mac_error := mid_air_collision(calc_etag)) is not None:
        # TODO: Provide form for double check instead of just an error.
        raise mac_error

    # total_stocks_table = {tuple(k.split("_")): v for k, v in form_data.items()}
    html_body = templates.pooling_form(pooling_frequency="1s", **mock_table_data())
    return HTMLResponse(html_body, status_code=200, headers={"Etag": calc_etag})


@router.get("/shares_pooling", response_class=HTMLResponse)
async def pooling_form(
    if_modified_response: IfModifiedResponse,
    templates: ComponentsTemplates,
):
    """
    Fetch form for shares.
    """
    html_body = templates.pooling_form(
        pooling_frequency="10s",
        **mock_table_data(),
    )
    return if_modified_response(html_body)
