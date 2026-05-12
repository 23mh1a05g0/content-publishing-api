from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.user import User
from ..models.post import Post
from ..models.revision import PostRevision
from ..schemas.revision import RevisionResponse
from ..services.auth_service import get_current_author

router = APIRouter(prefix="/posts", tags=["revisions"])

@router.get("/{post_id}/revisions", response_model=List[RevisionResponse])
def get_post_revisions(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    # Verify post ownership
    post = db.query(Post).filter(Post.id == post_id, Post.author_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    revisions = db.query(PostRevision).filter(PostRevision.post_id == post_id).order_by(PostRevision.revision_timestamp.desc()).all()
    return revisions
