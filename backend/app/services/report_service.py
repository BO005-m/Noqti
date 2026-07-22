from sqlalchemy.orm import Session
from typing import Optional, List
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


def generate_class_report_for_sheet_html(db: Session, class_id: UUID, grade_sheet_id: UUID) -> str:
    class_ = db.query(Class).filter(Class.id == class_id).first()
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not class_ or not grade_sheet:
        return ""

    # Get all grades for this sheet
    grades = db.query(Grade).filter(Grade.grade_sheet_id == grade_sheet_id).all()
    # Get all students for class
    students = {s.id: s for s in db.query(Student).filter(Student.class_id == class_id).all()}

    # Group grades by student id
    student_grades = {}
    for g in grades:
        if g.student_id not in student_grades:
            student_grades[g.student_id] = []
        student_grades[g.student_id].append(g)

    # Get exam labels from extracted_data or use subjects
    exam_labels = []
    if grade_sheet.extracted_data and "exam_labels" in grade_sheet.extracted_data:
        exam_labels = grade_sheet.extracted_data["exam_labels"]
    else:
        # Collect all unique subjects from grades
        subjects = set([g.subject for g in grades])
        exam_labels = sorted(subjects)

    # Calculate stats
    all_scores = [g.score for g in grades if g.score is not None]
    total_students = len(student_grades)
    average_score = round(sum(all_scores)/len(all_scores), 1) if all_scores else 0

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>تقرير ورقة الدرجات - {class_.name}</title>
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
        <h1>تقرير ورقة الدرجات</h1>
        <h2>الفصل: {class_.name}</h2>
        <h3>تاريخ الرفع: {grade_sheet.created_at.strftime('%Y-%m-%d')}</h3>

        <div class="stats">
            <div class="stat-box">
                <strong>عدد الطلاب:</strong> {total_students}
            </div>
            <div class="stat-box">
                <strong>المعدل العام:</strong> {average_score}
            </div>
        </div>

        <h3>الدرجات التفصيلية</h3>
        <table>
            <thead>
                <tr>
                    <th>الاسم</th>
                    {''.join([f'<th>{label}</th>' for label in exam_labels])}
                    <th>المعدل</th>
                </tr>
            </thead>
            <tbody>
    """

    for student_id, student_grade_list in student_grades.items():
        student = students.get(student_id, None)
        if not student:
            continue
        
        scores = {}
        for g in student_grade_list:
            scores[g.subject] = g.score
        
        row_scores = [scores.get(label, '') for label in exam_labels]
        valid_scores = [s for s in row_scores if s is not None and s != '']
        student_avg = round(sum(valid_scores)/len(valid_scores), 1) if valid_scores else 0

        html_content += f"""
            <tr>
                <td>{student.name}</td>
                {''.join([f'<td>{s if s is not None else ""}</td>' for s in row_scores])}
                <td>{student_avg}</td>
            </tr>
        """

    html_content += """
            </tbody>
        </table>
    </body>
    </html>
    """
    return html_content


def generate_class_report_for_sheet_pdf(db: Session, class_id: UUID, grade_sheet_id: UUID) -> Optional[bytes]:
    html_content = generate_class_report_for_sheet_html(db, class_id, grade_sheet_id)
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
