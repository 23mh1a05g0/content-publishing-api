from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from ..models.post import PostStatus

class PostBase(BaseModel):
    title: str
    content: str

class PostCreate(PostBase):
    pass

class PostUpdate(PostBase):
    pass

class PostSchedule(BaseModel):
    scheduled_for: datetime

class PostResponse(PostBase):
    id: int
    slug: str
    status: PostStatus
    author_id: int
    scheduled_for: Optional[datetime] = None
    published_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PaginatedPostResponse(BaseModel):
    items: List[PostResponse]
    total: int
    page: int
    size: int
