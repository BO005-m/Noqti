from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from uuid import UUID
from ..database import get_db
from ..models.user import User, Role
from ..models.class_ import Class
from ..models.student import Student
from ..models.grade_sheet import GradeSheet
from ..models.grade import Grade
from .security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token)
    if user_id is None:
        raise credentials_exception
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    return current_user


def is_admin_role(user: User) -> bool:
    return user.role in (Role.ADMIN, Role.SUPER_ADMIN)


async def require_admin(
    current_user: User = Depends(get_current_active_user)
) -> User:
    if not is_admin_role(current_user):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Droits administrateur requis"
        )
    return current_user


def can_access_class(user: User, class_: Class) -> bool:
    if user.role == Role.SUPER_ADMIN:
        return True
    if user.role == Role.ADMIN and user.school_id and class_.school_id == user.school_id:
        return True
    return class_.teacher_id == user.id


def get_authorized_class(class_id: UUID, current_user: User, db: Session) -> Class:
    class_ = db.query(Class).filter(Class.id == class_id).first()
    if not class_:
        raise HTTPException(status_code=404, detail="Classe introuvable / الفصل غير موجود")
    if not can_access_class(current_user, class_):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Accès non autorisé à cette classe"
        )
    return class_


def get_authorized_grade_sheet(grade_sheet_id: UUID, current_user: User, db: Session) -> GradeSheet:
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Feuille introuvable / غير موجود")
    get_authorized_class(grade_sheet.class_id, current_user, db)
    return grade_sheet


def get_authorized_student(student_id: UUID, current_user: User, db: Session) -> Student:
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    get_authorized_class(student.class_id, current_user, db)
    return student


def get_authorized_grade(grade_id: UUID, current_user: User, db: Session) -> Grade:
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    if not grade:
        raise HTTPException(status_code=404, detail="Grade not found")
    get_authorized_grade_sheet(grade.grade_sheet_id, current_user, db)
    return grade
