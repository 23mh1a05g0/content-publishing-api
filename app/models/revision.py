from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class PostRevision(Base):
    __tablename__ = "post_revisions"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), index=True)
    title_snapshot = Column(String, nullable=False)
    content_snapshot = Column(Text, nullable=False)
    revision_author_id = Column(Integer, ForeignKey("users.id"))
    revision_timestamp = Column(DateTime(timezone=True), server_default=func.now())

    post = relationship("Post", back_populates="revisions")
    author = relationship("User")
