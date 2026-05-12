from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from .routers import auth, posts, public, revisions, media
from .config import settings
import os

app = FastAPI(title="Content Publishing API")

# Mount media directory for public access
os.makedirs(settings.UPLOADS_DIR, exist_ok=True)
app.mount("/media", StaticFiles(directory=settings.UPLOADS_DIR), name="media")

# Include routers
app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(revisions.router)
app.include_router(media.router)
app.include_router(public.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Content Publishing API"}
