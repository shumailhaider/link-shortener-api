from pydantic import HttpUrl, BaseModel, ConfigDict
from datetime import datetime

class LinkCreate(BaseModel):
    url: HttpUrl

class LinkResponse(BaseModel):
    code: str
    original_url: str

class LinkStats(BaseModel):
    code: str
    original_url: str
    clicks: int
    created_at: datetime

    