from datetime import date

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from src.api.dependencies.db import PostgresShareRepoDependency
from src.api.dependencies.etags import IfModifiedResponse
from src.api.dependencies.templates import PagesTemplates
from src.api.dependencies.config import settings

router = APIRouter(
    tags=["pages"],
)


@router.get("/", response_class=HTMLResponse)
async def index(
    if_modified_response: IfModifiedResponse,
    repo: PostgresShareRepoDependency,
    templates: PagesTemplates,
):
    """
    Main page of the application
    """
    # breakpoint()
    now_ = date.today()
    documents = await repo.fetch_cube(moment=now_)

    html_body = templates.index(
        documents=documents,
        pooling_frequency=f"{settings.frontend.pooling_rate}s",
    )
    return if_modified_response(html_body)
