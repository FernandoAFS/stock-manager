from typing import Annotated
from fastapi import Depends
from src.frontend.main import (
    pages_factory,
    components_factory,
    PagesRender,
    ComponentsRender,
)

PagesTemplates = Annotated[PagesRender, Depends(pages_factory)]
ComponentsTemplates = Annotated[ComponentsRender, Depends(components_factory)]
