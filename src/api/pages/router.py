from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from src.api.dependencies.etags import IfModifiedResponse
from src.api.dependencies.templates import PagesTemplates

router = APIRouter(
    tags=["pages"],
)


@router.get("/", response_class=HTMLResponse)
def index(
    if_modified_response: IfModifiedResponse,
    templates: PagesTemplates,
):
    """
    Return the main page of the application
    """
    html_body = templates.index()
    return if_modified_response(html_body)
