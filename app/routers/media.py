from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from ..services.auth_service import get_current_author
from ..models.user import User
from ..config import settings
import os
import uuid
import shutil

router = APIRouter(prefix="/media", tags=["media"])

@router.post("/upload")
async def upload_media(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_author)
):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Only image files are allowed")
    
    # Ensure upload directory exists
    os.makedirs(settings.UPLOADS_DIR, exist_ok=True)
    
    # Generate unique filename
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(settings.UPLOADS_DIR, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Return a dummy URL for now (in a real app, this would be a public path)
    return {
        "filename": filename,
        "url": f"/media/{filename}"
    }
