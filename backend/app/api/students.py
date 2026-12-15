from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.student import Student
from ..models.grade import Grade
from ..schemas.student import StudentCreate, StudentUpdate, StudentResponse
from ..utils.dependencies import (
    get_current_active_user,
    get_authorized_class,
    get_authorized_student,
)

router = APIRouter(prefix="/students", tags=["Students"])


@router.get("/class/{class_id}", response_model=List[StudentResponse])
def get_students_by_class(
    class_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    get_authorized_class(class_id, current_user, db)
    return db.query(Student).filter(Student.class_id == class_id).all()


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(
    student_data: StudentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    get_authorized_class(student_data.class_id, current_user, db)
    db_student = Student(**student_data.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


@router.get("/{student_id}", response_model=StudentResponse)
def get_student(
    student_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_authorized_student(student_id, current_user, db)


@router.put("/{student_id}", response_model=StudentResponse)
def update_student(
    student_id: UUID,
    student_data: StudentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    student = get_authorized_student(student_id, current_user, db)

    update_data = student_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(student, field, value)

    db.commit()
    db.refresh(student)
    return student


@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(
    student_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    student = get_authorized_student(student_id, current_user, db)
    db.query(Grade).filter(Grade.student_id == student_id).delete(synchronize_session=False)
    db.delete(student)
    db.commit()
    return None
