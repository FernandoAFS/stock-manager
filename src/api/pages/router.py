from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from src.api.dependencies.etags import IfModifiedResponse
from src.api.dependencies.templates import PagesTemplates
from src.mock.mock_table import mock_table_data

router = APIRouter(
    tags=["pages"],
)


@router.get("/", response_class=HTMLResponse)
def index(
    if_modified_response: IfModifiedResponse,
    templates: PagesTemplates,
):
    """
    Main page of the application
    """
    html_body = templates.index(
        **mock_table_data(),
        pooling_frequency="10s",
    )
    return if_modified_response(html_body)
