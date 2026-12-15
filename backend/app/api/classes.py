from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from ..database import get_db
from ..models.user import User, Role
from ..models.class_ import Class
from ..models.student import Student
from ..models.grade_sheet import GradeSheet
from ..models.grade import Grade
from ..models.report import Report
from ..schemas.class_ import ClassCreate, ClassUpdate, ClassResponse
from ..utils.dependencies import get_current_active_user, get_authorized_class

router = APIRouter(prefix="/classes", tags=["Classes"])


@router.get("/", response_model=List[ClassResponse])
def get_classes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(Class)
    if current_user.role == Role.SUPER_ADMIN:
        pass
    elif current_user.role == Role.ADMIN and current_user.school_id:
        query = query.filter(Class.school_id == current_user.school_id)
    else:
        query = query.filter(Class.teacher_id == current_user.id)
    return query.offset(skip).limit(limit).all()


@router.post("/", response_model=ClassResponse, status_code=status.HTTP_201_CREATED)
def create_class(
    class_data: ClassCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if not current_user.school_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Utilisateur non lié à une école / المستخدم غير مرتبط بمدرسة"
        )

    db_class = Class(
        **class_data.model_dump(),
        school_id=current_user.school_id,
        teacher_id=current_user.id
    )
    db.add(db_class)
    db.commit()
    db.refresh(db_class)
    return db_class


@router.get("/{class_id}", response_model=ClassResponse)
def get_class(
    class_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_authorized_class(class_id, current_user, db)


@router.put("/{class_id}", response_model=ClassResponse)
def update_class(
    class_id: UUID,
    class_data: ClassUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    class_ = get_authorized_class(class_id, current_user, db)

    update_data = class_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(class_, field, value)

    db.commit()
    db.refresh(class_)
    return class_


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class(
    class_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    class_ = get_authorized_class(class_id, current_user, db)

    try:
        # Get all grade sheets for this class first
        grade_sheets = db.query(GradeSheet).filter(GradeSheet.class_id == class_id).all()
        grade_sheet_ids = [gs.id for gs in grade_sheets]

        if grade_sheet_ids:
            # Delete all grades related to those sheets first
            db.query(Grade).filter(Grade.grade_sheet_id.in_(grade_sheet_ids)).delete(
                synchronize_session=False
            )
            # Delete the grade sheets
            db.query(GradeSheet).filter(GradeSheet.id.in_(grade_sheet_ids)).delete(
                synchronize_session=False
            )

        # Delete reports referencing this class
        db.query(Report).filter(Report.class_id == class_id).delete(
            synchronize_session=False
        )

        # Delete students in the class
        db.query(Student).filter(Student.class_id == class_id).delete(
            synchronize_session=False
        )

        # Finally delete the class
        db.delete(class_)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la suppression / خطأ أثناء الحذف"
        )
    return None
