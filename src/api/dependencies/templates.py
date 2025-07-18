from typing import Annotated
from fastapi import Depends
from src.frontend.main import pages_factory, PagesRender

PagesTemplates = Annotated[PagesRender, Depends(pages_factory)]
