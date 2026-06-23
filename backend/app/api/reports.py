from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..utils.dependencies import get_current_active_user
from ..services.report_service import generate_class_report_pdf

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/class/{class_id}/pdf")
def get_class_report_pdf(
    class_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    pdf_bytes = generate_class_report_pdf(db, class_id)
    if not pdf_bytes:
        raise HTTPException(status_code=404, detail="Report could not be generated")
    
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=class-report-{class_id}.pdf"}
    )
