from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.grade import Grade
from ..schemas.grade import GradeCreate, GradeUpdate, GradeResponse
from ..utils.dependencies import (
    get_current_active_user,
    get_authorized_grade_sheet,
    get_authorized_student,
    get_authorized_grade,
)

router = APIRouter(prefix="/grades", tags=["Grades"])


@router.get("/sheet/{grade_sheet_id}", response_model=List[GradeResponse])
def get_grades_by_sheet(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    get_authorized_grade_sheet(grade_sheet_id, current_user, db)
    return db.query(Grade).filter(Grade.grade_sheet_id == grade_sheet_id).all()


@router.post("/", response_model=GradeResponse, status_code=status.HTTP_201_CREATED)
def create_grade(
    grade_data: GradeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    sheet = get_authorized_grade_sheet(grade_data.grade_sheet_id, current_user, db)
    student = get_authorized_student(grade_data.student_id, current_user, db)
    if student.class_id != sheet.class_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student does not belong to the grade sheet's class"
        )
    db_grade = Grade(**grade_data.model_dump())
    db.add(db_grade)
    db.commit()
    db.refresh(db_grade)
    return db_grade


@router.get("/{grade_id}", response_model=GradeResponse)
def get_grade(
    grade_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_authorized_grade(grade_id, current_user, db)


@router.put("/{grade_id}", response_model=GradeResponse)
def update_grade(
    grade_id: UUID,
    grade_data: GradeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade = get_authorized_grade(grade_id, current_user, db)

    update_data = grade_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(grade, field, value)

    db.commit()
    db.refresh(grade)
    return grade


@router.delete("/{grade_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grade(
    grade_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade = get_authorized_grade(grade_id, current_user, db)
    db.delete(grade)
    db.commit()
    return None
