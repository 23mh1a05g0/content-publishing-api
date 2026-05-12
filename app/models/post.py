from sqlalchemy import Column, Integer, String, Enum, DateTime, ForeignKey, Text, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
import enum
from sqlalchemy.dialects.postgresql import TSVECTOR

class PostStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"

class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    slug = Column(String, unique=True, index=True, nullable=False)
    content = Column(Text, nullable=False)
    status = Column(Enum(PostStatus), default=PostStatus.DRAFT, index=True)
    author_id = Column(Integer, ForeignKey("users.id"), index=True)
    
    scheduled_for = Column(DateTime(timezone=True), nullable=True, index=True)
    published_at = Column(DateTime(timezone=True), nullable=True, index=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Full-text search vector for PostgreSQL
    search_vector = Column(TSVECTOR)

    author = relationship("User", back_populates="posts")
    revisions = relationship("PostRevision", back_populates="post", cascade="all, delete-orphan")

    __table_args__ = (
        Index('idx_post_search_vector', 'search_vector', postgres_using='gin'),
    )
