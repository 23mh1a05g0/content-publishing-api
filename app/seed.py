from app.database import SessionLocal, engine, Base
from app.models.user import User, UserRole
from app.models.post import Post, PostStatus
from app.services.auth_service import get_password_hash
from app.services.post_service import generate_unique_slug
from sqlalchemy import func
from datetime import datetime, timedelta

def seed():
    # Create tables if they don't exist (fallback for alembic)
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    # Check if we already have users
    if db.query(User).first():
        print("Database already seeded.")
        db.close()
        return

    print("Seeding database...")
    
    # Create Authors
    author1 = User(
        username="author1",
        email="author1@example.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.AUTHOR
    )
    author2 = User(
        username="author2",
        email="author2@example.com",
        password_hash=get_password_hash("password123"),
        role=UserRole.AUTHOR
    )
    db.add_all([author1, author2])
    db.commit()
    db.refresh(author1)
    db.refresh(author2)

    # Create Posts
    posts = [
        {
            "title": "Welcome to our New Blog",
            "content": "This is our first post. We are excited to share our content with you!",
            "status": PostStatus.PUBLISHED,
            "author_id": author1.id,
            "published_at": datetime.utcnow() - timedelta(days=1)
        },
        {
            "title": "Future of Technology",
            "content": "Technology is evolving faster than ever. In this post, we explore...",
            "status": PostStatus.PUBLISHED,
            "author_id": author1.id,
            "published_at": datetime.utcnow()
        },
        {
            "title": "Deep Dive into FastAPI",
            "content": "FastAPI is a modern, fast (high-performance), web framework for building APIs with Python 3.7+ based on standard Python type hints.",
            "status": PostStatus.DRAFT,
            "author_id": author2.id
        }
    ]

    for p_data in posts:
        slug = generate_unique_slug(db, p_data["title"])
        post = Post(
            title=p_data["title"],
            content=p_data["content"],
            slug=slug,
            status=p_data["status"],
            author_id=p_data["author_id"],
            published_at=p_data.get("published_at")
        )
        post.search_vector = func.to_tsvector('english', post.title + ' ' + post.content)
        db.add(post)

    db.commit()
    print("Database seeding completed.")
    db.close()

if __name__ == "__main__":
    seed()
