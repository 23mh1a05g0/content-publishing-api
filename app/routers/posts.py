from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.user import User
from ..models.post import Post, PostStatus
from ..schemas.post import PostCreate, PostUpdate, PostResponse, PaginatedPostResponse, PostSchedule
from ..services.auth_service import get_current_author
from ..services import post_service

router = APIRouter(prefix="/posts", tags=["posts"])

@router.post("/", response_model=PostResponse)
def create_post(
    post_in: PostCreate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_author)
):
    return post_service.create_post(db, post_in, current_user.id)

@router.get("/", response_model=PaginatedPostResponse)
def list_my_posts(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    query = db.query(Post).filter(Post.author_id == current_user.id)
    total = query.count()
    items = query.offset((page - 1) * size).limit(size).all()
    return {"items": items, "total": total, "page": page, "size": size}

@router.get("/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    post = db.query(Post).filter(Post.id == post_id, Post.author_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post

@router.put("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post_in: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    post = db.query(Post).filter(Post.id == post_id, Post.author_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post_service.update_post(db, post, post_in, current_user.id)

@router.delete("/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    post = db.query(Post).filter(Post.id == post_id, Post.author_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    # Invalidate cache if it was published
    if post.status == PostStatus.PUBLISHED:
        from ..services.cache_service import invalidate_post_cache, invalidate_list_cache
        invalidate_post_cache(post.id)
        invalidate_list_cache()

    db.delete(post)
    db.commit()
    return {"detail": "Post deleted"}

@router.post("/{post_id}/publish", response_model=PostResponse)
def publish_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    post = db.query(Post).filter(Post.id == post_id, Post.author_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post_service.publish_post(db, post)

@router.post("/{post_id}/schedule", response_model=PostResponse)
def schedule_post(
    post_id: int,
    schedule_in: PostSchedule,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_author)
):
    post = db.query(Post).filter(Post.id == post_id, Post.author_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post_service.schedule_post(db, post, schedule_in.scheduled_for)
