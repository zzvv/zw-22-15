import os
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from app.routers.auth import get_current_user

router = APIRouter()

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'uploads')
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("")
def upload_image(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    allowed_ext = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}
    ext = os.path.splitext(file.filename or '')[1].lower()
    if ext not in allowed_ext:
        raise HTTPException(status_code=400, detail='不支持的图片格式')
    filename = f'{uuid.uuid4().hex}{ext}'
    filepath = os.path.join(UPLOAD_DIR, filename)
    with open(filepath, 'wb') as f:
        f.write(file.file.read())
    return {'url': f'/uploads/{filename}'}
