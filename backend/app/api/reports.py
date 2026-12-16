from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import io
import re
from urllib.parse import quote
from typing import List
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..utils.dependencies import get_current_active_user, get_authorized_class
from ..services.report_service import (
    _html_to_pdf_bytes,
    generate_class_report_for_sheet_html,
    generate_class_report_html,
    generate_exam_report_html,
)
from ..services.analytics_service import get_class_exam_labels

router = APIRouter(prefix="/reports", tags=["Reports"])


def _build_content_disposition(filename_utf8: str, fallback_ascii: str) -> str:
    safe_ascii = re.sub(r"[^A-Za-z0-9._-]", "_", fallback_ascii)
    encoded = quote(filename_utf8, safe="")
    return f"attachment; filename=\"{safe_ascii}\"; filename*=UTF-8''{encoded}"


@router.get("/class/{class_id}/exams", response_model=List[str])
def get_class_exams(
    class_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get list of all exams for a class (for frontend dropdowns)"""
    get_authorized_class(class_id, current_user, db)
    return get_class_exam_labels(db, class_id)


@router.post("/class/{class_id}/exam/{exam_label}/pdf")
def get_exam_report_pdf(
    class_id: UUID,
    exam_label: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Generate and download a report for a specific exam"""
    get_authorized_class(class_id, current_user, db)
    html_content = generate_exam_report_html(db, class_id, exam_label)
    if not html_content:
        raise HTTPException(
            status_code=404,
            detail="Aucune note validée trouvée pour cet examen"
        )
    pdf_bytes = _html_to_pdf_bytes(html_content)
    if not pdf_bytes:
        raise HTTPException(
            status_code=500,
            detail="Échec de la génération du PDF"
        )
    utf8_name = f"exam-report-{class_id}-{exam_label}.pdf"
    ascii_name = f"exam-report-{class_id}.pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": _build_content_disposition(utf8_name, ascii_name)}
    )


@router.get("/class/{class_id}/pdf")
def get_class_report_pdf(
    class_id: UUID,
    grade_sheet_id: UUID = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    get_authorized_class(class_id, current_user, db)
    if grade_sheet_id:
        html_content = generate_class_report_for_sheet_html(db, class_id, grade_sheet_id)
    else:
        html_content = generate_class_report_html(db, class_id)

    if not html_content:
        raise HTTPException(
            status_code=404,
            detail="Aucune donnée disponible pour générer ce rapport"
        )
    pdf_bytes = _html_to_pdf_bytes(html_content)
    if not pdf_bytes:
        raise HTTPException(
            status_code=500,
            detail="Échec de la génération du PDF"
        )

    filename = f"class-report-{class_id}" + (f"-sheet-{grade_sheet_id}" if grade_sheet_id else "") + ".pdf"
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": _build_content_disposition(filename, filename)}
    )
