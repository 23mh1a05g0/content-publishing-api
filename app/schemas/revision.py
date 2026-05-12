from pydantic import BaseModel
from datetime import datetime

class RevisionResponse(BaseModel):
    id: int
    post_id: int
    title_snapshot: str
    content_snapshot: str
    revision_author_id: int
    revision_timestamp: datetime

    class Config:
        from_attributes = True
