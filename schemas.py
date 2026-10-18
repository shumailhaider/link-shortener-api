from pydantic import HttpUrl, BaseModel

class LinkCreate(BaseModel):
    url: HttpUrl

class LinkResponse(BaseModel):
    code: str
    original_url: str
    