from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.grade_sheet import GradeSheet
from ..utils.dependencies import get_current_active_user
from ..services.report_service import generate_class_report_pdf, generate_class_report_for_sheet_pdf

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/class/{class_id}/pdf")
def get_class_report_pdf(
    class_id: UUID,
    grade_sheet_id: UUID = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if grade_sheet_id:
        pdf_bytes = generate_class_report_for_sheet_pdf(db, class_id, grade_sheet_id)
    else:
        pdf_bytes = generate_class_report_pdf(db, class_id)

    if not pdf_bytes:
        raise HTTPException(status_code=404, detail="Report could not be generated")
    
    filename = f"class-report-{class_id}" + (f"-sheet-{grade_sheet_id}" if grade_sheet_id else "") + ".pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
