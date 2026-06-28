from pydantic import BaseModel

class SearchParams(BaseModel):
    search: str
    location: str