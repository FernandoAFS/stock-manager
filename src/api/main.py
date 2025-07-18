from fastapi import FastAPI

from src.api.pages.router import router as pages_router


app = FastAPI()

app.include_router(pages_router)
