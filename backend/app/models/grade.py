from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Uuid
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base


class Grade(Base):
    __tablename__ = "grades"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    student_id = Column(Uuid, ForeignKey("students.id"), nullable=False)
    grade_sheet_id = Column(Uuid, ForeignKey("grade_sheets.id"), nullable=False)
    subject = Column(String(255),nullable=False)
    score = Column(Float, nullable=False)
    max_score = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="grades")
    grade_sheet = relationship("GradeSheet", back_populates="grades")
