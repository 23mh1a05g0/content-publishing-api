from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from ..models.post import Post, PostStatus
from ..models.revision import PostRevision
from ..schemas.post import PostCreate, PostUpdate
from slugify import slugify
import uuid
from datetime import datetime
from .cache_service import invalidate_post_cache, invalidate_list_cache

def generate_unique_slug(db: Session, title: str):
    base_slug = slugify(title)
    slug = base_slug
    while db.query(Post).filter(Post.slug == slug).first():
        slug = f"{base_slug}-{uuid.uuid4().hex[:6]}"
    return slug

def create_post(db: Session, post_in: PostCreate, author_id: int):
    slug = generate_unique_slug(db, post_in.title)
    db_post = Post(
        **post_in.model_dump(),
        slug=slug,
        author_id=author_id,
        status=PostStatus.DRAFT
    )
    # Update search vector
    db_post.search_vector = func.to_tsvector('english', db_post.title + ' ' + db_post.content)
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

def update_post(db: Session, db_post: Post, post_in: PostUpdate, author_id: int):
    # Create revision snapshot before update
    revision = PostRevision(
        post_id=db_post.id,
        title_snapshot=db_post.title,
        content_snapshot=db_post.content,
        revision_author_id=author_id
    )
    db.add(revision)

    # Update post
    update_data = post_in.model_dump()
    for field, value in update_data.items():
        setattr(db_post, field, value)
    
    # Refresh slug if title changed (optional, but requested for uniqueness)
    # db_post.slug = generate_unique_slug(db, db_post.title)
    
    # Update search vector
    db_post.search_vector = func.to_tsvector('english', db_post.title + ' ' + db_post.content)
    
    db.commit()
    db.refresh(db_post)
    
    # Invalidate cache if it was published
    if db_post.status == PostStatus.PUBLISHED:
        invalidate_post_cache(db_post.id)
        invalidate_list_cache()
        
    return db_post

def publish_post(db: Session, db_post: Post):
    db_post.status = PostStatus.PUBLISHED
    db_post.published_at = datetime.utcnow()
    db_post.scheduled_for = None
    db.commit()
    db.refresh(db_post)
    
    invalidate_list_cache()
    return db_post

def schedule_post(db: Session, db_post: Post, scheduled_for: datetime):
    db_post.status = PostStatus.SCHEDULED
    db_post.scheduled_for = scheduled_for
    db_post.published_at = None
    db.commit()
    db.refresh(db_post)
    return db_post
