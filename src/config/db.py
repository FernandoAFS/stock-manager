from pydantic import BaseModel


class DbSettings(BaseModel):
    db_url: str
