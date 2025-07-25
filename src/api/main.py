from fastapi import FastAPI

from src.api.pages.router import router as pages_router
from src.api.components.router import router as components_router


app = FastAPI()

app.include_router(pages_router)
app.include_router(components_router, prefix="/components")
