from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from weasyprint import HTML
import io
from ..models.class_ import Class
from ..models.student import Student
from ..models.grade import Grade
from ..models.grade_sheet import GradeSheet
from .analytics_service import get_class_analytics


def generate_class_report_html(db: Session, class_id: UUID) -> str:
    class_ = db.query(Class).filter(Class.id == class_id).first()
    if not class_:
        return ""
    
    analytics = get_class_analytics(db, class_id)
    students = db.query(Student).filter(Student.class_id == class_id).all()
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>تقرير الفصل - {class_.name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; direction: rtl; padding: 20px; }}
            h1 {{ color: #1E3A8A; text-align: center; }}
            .stats {{ display: flex; justify-content: space-around; margin: 20px 0; }}
            .stat-box {{ border: 1px solid #ddd; padding: 15px; border-radius: 8px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: right; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>تقرير الفصل: {class_.name}</h1>
        <h2>العام الدراسي: {class_.academic_year or 'غير محدد'}</h2>
        
        <div class="stats">
            <div class="stat-box">
                <strong>عدد الطلاب:</strong> {analytics['total_students']}
            </div>
            <div class="stat-box">
                <strong>المعدل العام:</strong> {analytics['average_score']}
            </div>
        </div>
        
        <h3>توزيع الدرجات</h3>
        <table>
            <tr><th>الفئة</th><th>العدد</th></tr>
            <tr><td>16-20</td><td>{analytics['grade_distribution']['16-20']}</td></tr>
            <tr><td>12-15.9</td><td>{analytics['grade_distribution']['12-15.9']}</td></tr>
            <tr><td>10-11.9</td><td>{analytics['grade_distribution']['10-11.9']}</td></tr>
            <tr><td>0-9.9</td><td>{analytics['grade_distribution']['0-9.9']}</td></tr>
        </table>
        
        <h3>أفضل 5 طلاب</h3>
        <table>
            <tr><th>الاسم</th><th>المعدل</th></tr>
            {''.join([f'<tr><td>{s["name"]}</td><td>{s["avg_score"]}</td></tr>' for s in analytics['top_performers']])}
        </table>
    </body>
    </html>
    """
    return html_content


def generate_class_report_pdf(db: Session, class_id: UUID) -> Optional[bytes]:
    html_content = generate_class_report_html(db, class_id)
    if not html_content:
        return None
    
    try:
        pdf_bytes = io.BytesIO()
        HTML(string=html_content).write_pdf(pdf_bytes)
        pdf_bytes.seek(0)
        return pdf_bytes.read()
    except Exception as e:
        print(f"PDF generation error: {e}")
        return None
