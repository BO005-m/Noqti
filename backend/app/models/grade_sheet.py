from sqlalchemy import Column, String, DateTime, ForeignKey, Enum, JSON, Uuid
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from ..database import Base
import enum


class GradeSheetStatus(str, enum.Enum):
    UPLOADED = "UPLOADED"
    PROCESSING = "PROCESSING"
    VALIDATED = "VALIDATED"
    ERROR = "ERROR"


class GradeSheet(Base):
    __tablename__ = "grade_sheets"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    class_id = Column(Uuid, ForeignKey("classes.id"), nullable=False)
    uploaded_by = Column(Uuid, ForeignKey("users.id"), nullable=False)
    image_url = Column(String(255), nullable=False)
    status = Column(Enum(GradeSheetStatus), default=GradeSheetStatus.UPLOADED, nullable=False)
    extracted_data = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    class_ = relationship("Class", back_populates="grade_sheets")
    uploaded_by_user = relationship("User", back_populates="grade_sheets")
    grades = relationship("Grade", back_populates="grade_sheet")
