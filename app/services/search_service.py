from sqlalchemy.orm import Session
from sqlalchemy import func
from ..models.post import Post, PostStatus

def search_published_posts(db: Session, query: str, page: int = 1, size: int = 10):
    offset = (page - 1) * size
    
    # Use PostgreSQL full-text search with rank
    search_query = func.plainto_tsquery('english', query)
    
    results_query = db.query(Post).filter(
        Post.status == PostStatus.PUBLISHED,
        Post.search_vector.op('@@')(search_query)
    ).order_by(
        func.ts_rank(Post.search_vector, search_query).desc()
    )
    
    total = results_query.count()
    items = results_query.offset(offset).limit(size).all()
    
    return items, total
