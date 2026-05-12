from .celery_app import celery_app
from ..database import SessionLocal
from ..models.post import Post, PostStatus
from datetime import datetime
from ..services.cache_service import invalidate_list_cache

@celery_app.task
def publish_scheduled_posts():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        # Find posts that are scheduled and whose time has passed
        scheduled_posts = db.query(Post).filter(
            Post.status == PostStatus.SCHEDULED,
            Post.scheduled_for <= now
        ).all()
        
        if not scheduled_posts:
            return f"No posts to publish at {now}"
        
        published_count = 0
        for post in scheduled_posts:
            # Transactionally update status to published
            post.status = PostStatus.PUBLISHED
            post.published_at = now
            post.scheduled_for = None
            published_count += 1
        
        db.commit()
        
        # Invalidate list cache if anything was published
        if published_count > 0:
            invalidate_list_cache()
            
        return f"Successfully published {published_count} posts at {now}"
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()
