from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
import html
import io
import os
import re
import shutil
import subprocess
import tempfile
from ..models.class_ import Class
from ..models.student import Student
from ..models.grade import Grade
from ..models.grade_sheet import GradeSheet
from .analytics_service import get_class_analytics


# ─── Conversion HTML -> PDF (WeasyPrint -> Edge/Chrome -> Pillow) ───────────
_WINDOWS_BROWSER_PATHS = (
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
)


def _find_headless_browser() -> Optional[str]:
    for path in _WINDOWS_BROWSER_PATHS:
        if os.path.exists(path):
            return path
    for cmd in ("msedge", "google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(cmd)
        if found:
            return found
    return None


def _render_pdf_with_browser(html_content: str) -> Optional[bytes]:
    browser = _find_headless_browser()
    if not browser:
        return None
    with tempfile.TemporaryDirectory() as tmpdir:
        html_path = os.path.join(tmpdir, "report.html")
        pdf_path = os.path.join(tmpdir, "report.pdf")
        profile_dir = os.path.join(tmpdir, "profile")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        file_url = "file:///" + html_path.replace(os.sep, "/")
        res = subprocess.run(
            [
                browser,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--disable-extensions",
                "--disable-background-networking",
                "--no-first-run",
                "--no-default-browser-check",
                "--no-pdf-header-footer",
                f"--user-data-dir={profile_dir}",
                f"--print-to-pdf={pdf_path}",
                file_url,
            ],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if res.returncode == 0 and os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 0:
            with open(pdf_path, "rb") as f:
                return f.read()
    return None


def _render_pdf_with_pillow(html_content: str) -> Optional[bytes]:
    from PIL import Image, ImageDraw, ImageFont

    text = re.sub(r"<style[\s\S]*?</style>", "", html_content, flags=re.IGNORECASE)
    text = re.sub(r"<(tr|p|h1|h2|h3|div|li)[^>]*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<(th|td)[^>]*>", " | ", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    lines = [html.unescape(line).strip() for line in text.splitlines() if line.strip()]

    img = Image.new("RGB", (1240, max(1754, 120 + len(lines) * 34)), "white")
    draw = ImageDraw.Draw(img)
    font = None
    for font_path in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(font_path):
            font = ImageFont.truetype(font_path, 22)
            break
    if font is None:
        font = ImageFont.load_default()

    y = 60
    for line in lines:
        draw.text((60, y), line[:110], fill="black", font=font)
        y += 32

    out = io.BytesIO()
    img.save(out, format="PDF")
    return out.getvalue()


def _html_to_pdf_bytes(html_content: str) -> Optional[bytes]:
    if not html_content:
        return None
    try:
        from weasyprint import HTML

        pdf_bytes = io.BytesIO()
        HTML(string=html_content).write_pdf(pdf_bytes)
        data = pdf_bytes.getvalue()
        if data:
            return data
    except Exception as e:
        print(f"WeasyPrint unavailable, falling back to headless browser: {e}")

    try:
        browser_pdf = _render_pdf_with_browser(html_content)
        if browser_pdf:
            return browser_pdf
    except Exception as e:
        print(f"Browser PDF fallback error: {e}")

    try:
        return _render_pdf_with_pillow(html_content)
    except Exception as e:
        print(f"Pillow PDF fallback error: {e}")
        return None


# ─── Filtre qualité des noms ────────────────────────────────────────────────
def _is_valid_student_name(name: str) -> bool:
    """Rejeter uniquement les noms vides."""
    return bool(name and name.strip())


# ─── Dédoublonnage : garder une seule note par étudiant par examen ──────────
def _get_unique_student_grades(db: Session, class_id: UUID, exam_label: str):
    """
    Récupère une seule note par étudiant pour un examen donné.
    En cas de doublons, prend la note la plus récente (created_at desc).
    """
    rows = (
        db.query(Student, Grade)
        .join(Grade, Grade.student_id == Student.id)
        .join(GradeSheet, Grade.grade_sheet_id == GradeSheet.id)
        .filter(
            GradeSheet.class_id == class_id,
            Grade.subject == exam_label,
            Grade.score.isnot(None),
        )
        .order_by(Grade.created_at.desc())
        .all()
    )

    latest_by_student = {}
    for student, grade in rows:
        if not _is_valid_student_name(student.name):
            continue
        if student.id not in latest_by_student:
            latest_by_student[student.id] = (student, grade)

    return sorted(latest_by_student.values(), key=lambda pair: pair[0].name)


# ─── Rapport global de classe ────────────────────────────────────────────────
def generate_class_report_html(db: Session, class_id: UUID) -> str:
    class_ = db.query(Class).filter(Class.id == class_id).first()
    if not class_:
        return ""

    analytics = get_class_analytics(db, class_id)
    dist = analytics.get("grade_distribution") or {}
    safe_class_name = html.escape(class_.name)
    safe_year = html.escape(class_.academic_year or "غير محدد")

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>تقرير الفصل - {safe_class_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; direction: rtl; padding: 20px; }}
            h1 {{ color: #1E3A8A; text-align: center; }}
            .stats {{ display: flex; justify-content: space-around; margin: 20px 0; flex-wrap: wrap; gap: 10px; }}
            .stat-box {{ border: 1px solid #ddd; padding: 15px; border-radius: 8px; min-width: 150px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: right; }}
            th {{ background-color: #f2f2f2; }}
        </style>
    </head>
    <body>
        <h1>تقرير الفصل: {safe_class_name}</h1>
        <h2>العام الدراسي: {safe_year}</h2>

        <div class="stats">
            <div class="stat-box"><strong>عدد الطلاب:</strong> {analytics['total_students']}</div>
            <div class="stat-box"><strong>المعدل العام:</strong> {analytics['average_score']}</div>
        </div>

        <h3>توزيع الدرجات</h3>
        <table>
            <tr><th>الفئة</th><th>العدد</th></tr>
            <tr><td>16-20</td><td>{dist.get('16-20', 0)}</td></tr>
            <tr><td>12-15.9</td><td>{dist.get('12-15.9', 0)}</td></tr>
            <tr><td>10-11.9</td><td>{dist.get('10-11.9', 0)}</td></tr>
            <tr><td>0-9.9</td><td>{dist.get('0-9.9', 0)}</td></tr>
        </table>

        <h3>أفضل 5 طلاب</h3>
        <table>
            <tr><th>الاسم</th><th>المعدل</th></tr>
            {''.join([f"<tr><td>{html.escape(str(s['name']))}</td><td>{s['avg_score']}</td></tr>" for s in analytics['top_performers']])}
        </table>
    </body>
    </html>
    """
    return html_content


def generate_class_report_pdf(db: Session, class_id: UUID) -> Optional[bytes]:
    html_content = generate_class_report_html(db, class_id)
    if not html_content:
        return None
    return _html_to_pdf_bytes(html_content)


# ─── Rapport par examen (corrigé) ────────────────────────────────────────────
def generate_exam_report_html(db: Session, class_id: UUID, exam_label: str) -> str:
    class_ = db.query(Class).filter(Class.id == class_id).first()
    if not class_:
        return ""

    # ✅ Une seule note par étudiant, noms valides uniquement
    student_grades = _get_unique_student_grades(db, class_id, exam_label)

    total = len(student_grades)
    if total == 0:
        return ""

    scores = [g.score for _, g in student_grades]
    average = round(sum(scores) / total, 2) if scores else 0
    max_score = max(scores) if scores else 0
    min_score = min(scores) if scores else 0
    success_count = sum(1 for s in scores if s >= 10)
    success_rate = round((success_count / total) * 100, 2) if total > 0 else 0

    max_student = html.escape(next((s.name for s, g in student_grades if g.score == max_score), ""))
    min_student = html.escape(next((s.name for s, g in student_grades if g.score == min_score), ""))
    safe_exam_label = html.escape(exam_label)
    safe_class_name = html.escape(class_.name)
    safe_year = html.escape(class_.academic_year or "غير محدد")

    # Distribution
    distribution = {"0-5": 0, "5-10": 0, "10-15": 0, "15-20": 0}
    for score in scores:
        if score < 5:
            distribution["0-5"] += 1
        elif score < 10:
            distribution["5-10"] += 1
        elif score < 15:
            distribution["10-15"] += 1
        else:
            distribution["15-20"] += 1

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>تقرير الامتحان: {safe_exam_label} - {safe_class_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; direction: rtl; padding: 20px; font-size: 14px; }}
            h1 {{ color: #1E3A8A; text-align: center; font-size: 20px; }}
            h2, h3 {{ text-align: center; color: #333; }}
            .stats {{ display: flex; flex-wrap: wrap; justify-content: space-around; gap: 12px; margin: 20px 0; }}
            .stat-box {{
                border: 1px solid #ddd;
                padding: 12px 18px;
                border-radius: 8px;
                min-width: 160px;
                text-align: center;
                background: #f9f9f9;
            }}
            .stat-box strong {{ display: block; color: #555; font-size: 12px; margin-bottom: 4px; }}
            .stat-box span {{ font-size: 18px; font-weight: bold; color: #1E3A8A; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px 12px; text-align: right; }}
            th {{ background-color: #1E3A8A; color: white; }}
            tr:nth-child(even) {{ background-color: #f5f5f5; }}
            .success {{ color: green; font-weight: bold; }}
            .fail {{ color: red; }}
            .section-title {{
                margin-top: 30px;
                padding: 8px;
                background: #1E3A8A;
                color: white;
                border-radius: 4px;
                font-size: 15px;
            }}
        </style>
    </head>
    <body>
        <h1>تقرير الامتحان: {safe_exam_label}</h1>
        <h2>الفصل: {safe_class_name}</h2>
        <h3>العام الدراسي: {safe_year}</h3>

        <p class="section-title">توزيع الدرجات</p>
        <table>
            <thead>
                <tr>
                    <th>الفئة</th>
                    <th>عدد الطلاب</th>
                    <th>النسبة المئوية</th>
                </tr>
            </thead>
            <tbody>
    """

    for interval, count in distribution.items():
        pct = round((count / total) * 100, 2) if total > 0 else 0
        html_content += f"""
                <tr>
                    <td>{interval}</td>
                    <td>{count}</td>
                    <td>{pct}%</td>
                </tr>
        """

    html_content += f"""
            </tbody>
        </table>

        <p class="section-title">تحليل وإحصائيات</p>
        <div class="stats">
            <div class="stat-box">
                <strong>عدد الطلاب</strong>
                <span>{total}</span>
            </div>
            <div class="stat-box">
                <strong>المعدل العام</strong>
                <span>{average}</span>
            </div>
            <div class="stat-box">
                <strong>الدرجة العليا</strong>
                <span>{max_score}</span>
                <small>{max_student}</small>
            </div>
            <div class="stat-box">
                <strong>الدرجة الصغرى</strong>
                <span>{min_score}</span>
                <small>{min_student}</small>
            </div>
            <div class="stat-box">
                <strong>معدل النجاح</strong>
                <span>{success_rate}%</span>
            </div>
        </div>

        <p class="section-title">الدرجات التفصيلية</p>
        <table>
            <thead>
                <tr>
                    <th>#</th>
                    <th>الاسم</th>
                    <th>الدرجة / 20</th>
                    <th>النتيجة</th>
                </tr>
            </thead>
            <tbody>
    """

    for i, (student, grade) in enumerate(student_grades, 1):
        result_class = "success" if grade.score >= 10 else "fail"
        result_text = "ناجح ✓" if grade.score >= 10 else "راسب ✗"
        html_content += f"""
                <tr>
                    <td>{i}</td>
                    <td>{html.escape(student.name)}</td>
                    <td>{grade.score}</td>
                    <td class="{result_class}">{result_text}</td>
                </tr>
        """

    html_content += """
            </tbody>
        </table>
    </body>
    </html>
    """
    return html_content


def generate_exam_report_pdf(db: Session, class_id: UUID, exam_label: str) -> Optional[bytes]:
    html_content = generate_exam_report_html(db, class_id, exam_label)
    if not html_content:
        return None
    return _html_to_pdf_bytes(html_content)


# ─── Rapport par feuille spécifique ──────────────────────────────────────────
def generate_class_report_for_sheet_html(db: Session, class_id: UUID, grade_sheet_id: UUID) -> str:
    class_ = db.query(Class).filter(Class.id == class_id).first()
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not class_ or not grade_sheet:
        return ""

    grades = db.query(Grade).filter(Grade.grade_sheet_id == grade_sheet_id).all()
    students = {s.id: s for s in db.query(Student).filter(Student.class_id == class_id).all()}

    student_grades = {}
    for g in grades:
        if g.student_id not in student_grades:
            student_grades[g.student_id] = []
        student_grades[g.student_id].append(g)

    exam_labels = []
    if grade_sheet.extracted_data and "exam_labels" in grade_sheet.extracted_data:
        exam_labels = grade_sheet.extracted_data["exam_labels"]
    else:
        subjects = set([g.subject for g in grades])
        exam_labels = sorted(subjects)

    all_scores = [g.score for g in grades if g.score is not None]
    total_students = len(student_grades)
    average_score = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0

    safe_class_name = html.escape(class_.name)
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>تقرير ورقة الدرجات - {safe_class_name}</title>
        <style>
            body {{ font-family: Arial, sans-serif; direction: rtl; padding: 20px; }}
            h1 {{ color: #1E3A8A; text-align: center; }}
            .stats {{ display: flex; justify-content: space-around; margin: 20px 0; flex-wrap: wrap; gap: 10px; }}
            .stat-box {{ border: 1px solid #ddd; padding: 15px; border-radius: 8px; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: right; }}
            th {{ background-color: #1E3A8A; color: white; }}
            tr:nth-child(even) {{ background-color: #f5f5f5; }}
        </style>
    </head>
    <body>
        <h1>تقرير ورقة الدرجات</h1>
        <h2>الفصل: {safe_class_name}</h2>
        <h3>تاريخ الرفع: {grade_sheet.created_at.strftime('%Y-%m-%d')}</h3>

        <div class="stats">
            <div class="stat-box"><strong>عدد الطلاب:</strong> {total_students}</div>
            <div class="stat-box"><strong>المعدل العام:</strong> {average_score}</div>
        </div>

        <h3>الدرجات التفصيلية</h3>
        <table>
            <thead>
                <tr>
                    <th>الاسم</th>
                    {''.join([f'<th>{html.escape(str(label))}</th>' for label in exam_labels])}
                    <th>المعدل</th>
                </tr>
            </thead>
            <tbody>
    """

    for student_id, student_grade_list in student_grades.items():
        student = students.get(student_id)
        if not student or not _is_valid_student_name(student.name):
            continue

        scores = {g.subject: g.score for g in student_grade_list}
        row_scores = [scores.get(label) for label in exam_labels]
        valid_scores = [s for s in row_scores if s is not None]
        student_avg = round(sum(valid_scores) / len(valid_scores), 1) if valid_scores else 0

        html_content += f"""
            <tr>
                <td>{html.escape(student.name)}</td>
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
    return _html_to_pdf_bytes(html_content)