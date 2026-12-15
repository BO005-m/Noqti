from sqlalchemy import Column, String, DateTime, ForeignKey, Uuid
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base


class Class(Base):
    __tablename__ = "classes"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    school_id = Column(Uuid, ForeignKey("schools.id"), nullable=False)
    teacher_id = Column(Uuid, ForeignKey("users.id"), nullable=False)
    academic_year = Column(String(100))
    level = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    school = relationship("School", back_populates="classes")
    teacher = relationship("User", back_populates="classes")
    students = relationship("Student", back_populates="class_")
    grade_sheets = relationship("GradeSheet", back_populates="class_")
