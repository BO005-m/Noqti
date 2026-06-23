from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.upload import Upload
from ..schemas.upload import UploadCreate, UploadUpdate, UploadResponse
from ..utils.dependencies import get_current_active_user
from ..services.cloudinary_service import upload_image_from_bytes

router = APIRouter(prefix="/uploads", tags=["Uploads"])


@router.get("/", response_model=List[UploadResponse])
def get_uploads(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    uploads = db.query(Upload).filter(Upload.user_id == current_user.id).offset(skip).limit(limit).all()
    return uploads


@router.post("/", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def create_upload(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Read file content
    file_bytes = await file.read()
    
    # Upload to Cloudinary
    file_url = upload_image_from_bytes(file_bytes)
    if not file_url:
        raise HTTPException(status_code=500, detail="Failed to upload file")
    
    # Create upload record
    db_upload = Upload(
        user_id=current_user.id,
        file_name=file.filename,
        file_path=file_url,
        file_size=str(len(file_bytes)),
        mime_type=file.content_type
    )
    db.add(db_upload)
    db.commit()
    db.refresh(db_upload)
    
    return db_upload


@router.get("/{upload_id}", response_model=UploadResponse)
def get_upload(
    upload_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    upload = db.query(Upload).filter(
        Upload.id == upload_id,
        Upload.user_id == current_user.id
    ).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    return upload


@router.delete("/{upload_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_upload(
    upload_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    upload = db.query(Upload).filter(
        Upload.id == upload_id,
        Upload.user_id == current_user.id
    ).first()
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    db.delete(upload)
    db.commit()
    return None
