from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.grade_sheet import GradeSheet, GradeSheetStatus
from ..schemas.grade_sheet import GradeSheetCreate, GradeSheetUpdate, GradeSheetResponse
from ..utils.dependencies import get_current_active_user
from ..services.cloudinary_service import upload_image_from_bytes
from ..services.ocr_service import process_grade_sheet

router = APIRouter(prefix="/grade-sheets", tags=["Grade Sheets"])


def process_grade_sheet_background(db_session, grade_sheet_id: UUID, image_bytes: bytes):
    try:
        db = next(db_session())
        grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
        if grade_sheet:
            grade_sheet.status = GradeSheetStatus.PROCESSING
            db.commit()
            
            # Process OCR
            extracted_data = process_grade_sheet(image_bytes)
            
            grade_sheet.extracted_data = extracted_data
            grade_sheet.status = GradeSheetStatus.VALIDATED
            db.commit()
    except Exception as e:
        print(f"Background processing error: {e}")
        db = next(db_session())
        grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
        if grade_sheet:
            grade_sheet.status = GradeSheetStatus.ERROR
            db.commit()


@router.get("/", response_model=List[GradeSheetResponse])
def get_grade_sheets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade_sheets = db.query(GradeSheet).offset(skip).limit(limit).all()
    return grade_sheets


@router.post("/upload", response_model=GradeSheetResponse, status_code=status.HTTP_201_CREATED)
async def upload_grade_sheet(
    class_id: UUID,
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Read file content
    image_bytes = await file.read()
    
    # Upload to Cloudinary
    image_url = upload_image_from_bytes(image_bytes)
    if not image_url:
        raise HTTPException(status_code=500, detail="Failed to upload image")
    
    # Create grade sheet record
    db_grade_sheet = GradeSheet(
        class_id=class_id,
        uploaded_by=current_user.id,
        image_url=image_url,
        status=GradeSheetStatus.UPLOADED
    )
    db.add(db_grade_sheet)
    db.commit()
    db.refresh(db_grade_sheet)
    
    # Process OCR in background
    if background_tasks:
        background_tasks.add_task(
            process_grade_sheet_background,
            lambda: get_db(),
            db_grade_sheet.id,
            image_bytes
        )
    
    return db_grade_sheet


@router.get("/{grade_sheet_id}", response_model=GradeSheetResponse)
def get_grade_sheet(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")
    return grade_sheet


@router.put("/{grade_sheet_id}", response_model=GradeSheetResponse)
def update_grade_sheet(
    grade_sheet_id: UUID,
    grade_sheet_data: GradeSheetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")
    
    update_data = grade_sheet_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(grade_sheet, field, value)
    
    db.commit()
    db.refresh(grade_sheet)
    return grade_sheet


@router.delete("/{grade_sheet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grade_sheet(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")
    db.delete(grade_sheet)
    db.commit()
    return None
