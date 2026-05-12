from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.post import Post, PostStatus
from ..schemas.post import PostResponse, PaginatedPostResponse
from ..services import cache_service, search_service
from ..config import settings

router = APIRouter(prefix="/public", tags=["public"])

@router.get("/posts", response_model=PaginatedPostResponse)
def list_published_posts(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    cache_key = cache_service.get_list_cache_key(page, size)
    cached_data = cache_service.get_cache(cache_key)
    if cached_data:
        return cached_data

    query = db.query(Post).filter(Post.status == PostStatus.PUBLISHED)
    total = query.count()
    items = query.order_by(Post.published_at.desc()).offset((page - 1) * size).limit(size).all()
    
    # Need to convert to dict for JSON serialization in cache
    # This is a bit simplified, usually you'd use a more robust serializer
    response_data = {
        "items": [PostResponse.model_validate(item).model_dump(mode='json') for item in items],
        "total": total,
        "page": page,
        "size": size
    }
    
    cache_service.set_cache(cache_key, response_data, settings.CACHE_LIST_TTL)
    return response_data

@router.get("/posts/{post_id}", response_model=PostResponse)
def get_published_post(post_id: int, db: Session = Depends(get_db)):
    cache_key = cache_service.get_post_cache_key(post_id)
    cached_data = cache_service.get_cache(cache_key)
    if cached_data:
        return cached_data

    post = db.query(Post).filter(Post.id == post_id, Post.status == PostStatus.PUBLISHED).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    response_data = PostResponse.model_validate(post).model_dump(mode='json')
    cache_service.set_cache(cache_key, response_data, settings.CACHE_POST_TTL)
    return response_data

@router.get("/search", response_model=PaginatedPostResponse)
def search_posts(
    q: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    items, total = search_service.search_published_posts(db, q, page, size)
    return {"items": items, "total": total, "page": page, "size": size}
