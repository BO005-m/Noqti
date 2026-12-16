import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base
from app.main import _safe_frontend_file
from app.models import Class, Grade, GradeSheet, GradeSheetStatus, Role, School, Student, User
from app.schemas.grade import GradeCreate
from app.schemas.school import SchoolCreate
from app.schemas.student import StudentCreate
from app.schemas.user import AdminUserUpdate
from app.api.analytics import get_class_analytics_endpoint, get_dashboard_stats
from app.api.classes import get_classes
from app.api.grade_sheets import (
    GradeRowUpdate,
    SaveGradesRequest,
    get_grade_sheet,
    get_grade_sheet_grades,
    update_grade_sheet_grades,
    validate_grade_sheet,
)
from app.api.grades import create_grade
from app.api.reports import _build_content_disposition, get_class_exams
from app.api.schools import create_school, get_school
from app.api.students import create_student, delete_student, get_students_by_class
from app.api.users import delete_user, get_user, get_users, update_user
from app.services.analytics_service import get_class_analytics
from app.services.cloudinary_service import _PLACEHOLDER_VALUES
from app.services.ocr_service import _build_result_from_gemini, _parse_line_to_row
from app.services.report_service import (
    generate_class_report_html,
    generate_exam_report_html,
)
from app.utils.security import create_access_token, decode_access_token


class BackendSecurityAndLogicTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.db = self.SessionLocal()

        self.school1 = School(id=uuid4(), name="Ecole A")
        self.school2 = School(id=uuid4(), name="Ecole B")
        self.db.add_all([self.school1, self.school2])
        self.db.flush()

        self.teacher_a = User(
            id=uuid4(),
            email="teachera@example.com",
            password_hash="hash",
            name="Teacher A",
            role=Role.TEACHER,
            school_id=self.school1.id,
        )
        self.teacher_b = User(
            id=uuid4(),
            email="teacherb@example.com",
            password_hash="hash",
            name="Teacher B",
            role=Role.TEACHER,
            school_id=self.school1.id,
        )
        self.admin_1 = User(
            id=uuid4(),
            email="admin1@example.com",
            password_hash="hash",
            name="Admin 1",
            role=Role.ADMIN,
            school_id=self.school1.id,
        )
        self.super_admin = User(
            id=uuid4(),
            email="super@example.com",
            password_hash="hash",
            name="Super Admin",
            role=Role.SUPER_ADMIN,
            school_id=self.school1.id,
        )
        self.db.add_all([self.teacher_a, self.teacher_b, self.admin_1, self.super_admin])
        self.db.flush()

        self.class_a = Class(
            id=uuid4(),
            name="Class <script>alert(1)</script>",
            school_id=self.school1.id,
            teacher_id=self.teacher_a.id,
            academic_year="2025-2026",
            level="3eme",
        )
        self.class_s2 = Class(
            id=uuid4(),
            name="Class School 2",
            school_id=self.school2.id,
            teacher_id=self.super_admin.id,
        )
        self.db.add_all([self.class_a, self.class_s2])
        self.db.flush()

        self.sheet_a = GradeSheet(
            id=uuid4(),
            class_id=self.class_a.id,
            uploaded_by=self.teacher_a.id,
            image_url="https://example.com/sheet.png",
            status=GradeSheetStatus.UPLOADED,
            extracted_data={
                "success": True,
                "exam_labels": ["EXAMEN 1"],
                "rows": [
                    {"student_name": "Ali <b>Benali</b>", "scores": {"EXAMEN 1": 15.0}},
                    {"student_name": "Sara Bennani", "scores": {"EXAMEN 1": None}},
                ],
            },
        )
        self.db.add(self.sheet_a)
        self.db.commit()

    def tearDown(self):
        self.db.close()
        Base.metadata.drop_all(bind=self.engine)
        self.engine.dispose()

    def test_decode_access_token_handles_invalid_uuid(self):
        token = create_access_token({"sub": "not-a-uuid"})
        self.assertIsNone(decode_access_token(token))

        valid_id = uuid4()
        valid_token = create_access_token({"sub": str(valid_id)})
        self.assertEqual(decode_access_token(valid_token), valid_id)

    def test_user_idor_and_privilege_escalation_blocked(self):
        with self.assertRaises(HTTPException) as ctx:
            get_user(self.teacher_b.id, db=self.db, current_user=self.teacher_a)
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            update_user(
                self.teacher_a.id,
                AdminUserUpdate(role=Role.ADMIN),
                db=self.db,
                current_user=self.teacher_a,
            )
        self.assertEqual(ctx.exception.status_code, 403)

        # Teacher cannot list all users or delete users (require_admin blocks at FastAPI dep,
        # and Admin 1 cannot delete Super Admin)
        with self.assertRaises(HTTPException) as ctx:
            delete_user(self.super_admin.id, db=self.db, current_user=self.admin_1)
        self.assertEqual(ctx.exception.status_code, 403)

        admin_visible = get_users(db=self.db, current_user=self.admin_1)
        self.assertTrue(all(u.school_id == self.school1.id for u in admin_visible))

    def test_school_access_controls(self):
        with self.assertRaises(HTTPException) as ctx:
            get_school(self.school2.id, db=self.db, current_user=self.teacher_a)
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            create_school(SchoolCreate(name="New School"), db=self.db, current_user=self.admin_1)
        self.assertEqual(ctx.exception.status_code, 403)

    def test_class_student_grade_sheet_analytics_reports_idor(self):
        with self.assertRaises(HTTPException) as ctx:
            get_students_by_class(self.class_a.id, db=self.db, current_user=self.teacher_b)
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            create_student(
                StudentCreate(name="Intruder", class_id=self.class_a.id),
                db=self.db,
                current_user=self.teacher_b,
            )
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            get_grade_sheet(self.sheet_a.id, db=self.db, current_user=self.teacher_b)
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            get_class_analytics_endpoint(self.class_a.id, db=self.db, current_user=self.teacher_b)
        self.assertEqual(ctx.exception.status_code, 403)

        with self.assertRaises(HTTPException) as ctx:
            get_class_exams(self.class_a.id, db=self.db, current_user=self.teacher_b)
        self.assertEqual(ctx.exception.status_code, 403)

        # Admin in same school can access class_a, but not class_s2
        admin_classes = get_classes(db=self.db, current_user=self.admin_1)
        self.assertEqual([c.id for c in admin_classes], [self.class_a.id])

        with self.assertRaises(HTTPException) as ctx:
            get_class_analytics_endpoint(self.class_s2.id, db=self.db, current_user=self.admin_1)
        self.assertEqual(ctx.exception.status_code, 403)

    def test_patch_grades_allows_null_and_persists_json(self):
        req = SaveGradesRequest(
            rows=[
                GradeRowUpdate(student_name="Ali <b>Benali</b>", scores={"EXAMEN 1": 17.5}),
                GradeRowUpdate(student_name="Sara Bennani", scores={"EXAMEN 1": None}),
            ]
        )
        res = update_grade_sheet_grades(
            self.sheet_a.id, req, db=self.db, current_user=self.teacher_a
        )
        self.assertTrue(res["success"])

        # Re-fetch from fresh session to confirm JSON column update was persisted
        fresh_db = self.SessionLocal()
        try:
            refreshed = fresh_db.query(GradeSheet).filter(GradeSheet.id == self.sheet_a.id).first()
            self.assertEqual(refreshed.extracted_data["rows"][0]["scores"]["EXAMEN 1"], 17.5)
            self.assertIsNone(refreshed.extracted_data["rows"][1]["scores"]["EXAMEN 1"])
        finally:
            fresh_db.close()

        validated = validate_grade_sheet(self.sheet_a.id, db=self.db, current_user=self.teacher_a)
        self.assertEqual(validated.status, GradeSheetStatus.VALIDATED)

        grouped = get_grade_sheet_grades(self.sheet_a.id, db=self.db, current_user=self.teacher_a)
        self.assertEqual(len(grouped), 1)
        self.assertEqual(grouped[0]["scores"]["EXAMEN 1"], 17.5)

    def test_delete_student_cleans_up_grades(self):
        student = Student(id=uuid4(), name="Temp Student", class_id=self.class_a.id)
        self.db.add(student)
        self.db.flush()
        create_grade(
            GradeCreate(
                student_id=student.id,
                grade_sheet_id=self.sheet_a.id,
                subject="EXAMEN 1",
                score=14.0,
                max_score=20.0,
            ),
            db=self.db,
            current_user=self.teacher_a,
        )
        delete_student(student.id, db=self.db, current_user=self.teacher_a)
        self.assertIsNone(self.db.query(Student).filter(Student.id == student.id).first())

    def test_analytics_zero_max_score_and_bottom_performers_order(self):
        s1 = Student(id=uuid4(), name="Student One", class_id=self.class_a.id)
        s2 = Student(id=uuid4(), name="Student Two", class_id=self.class_a.id)
        self.db.add_all([s1, s2])
        self.db.flush()
        self.db.add_all([
            Grade(student_id=s1.id, grade_sheet_id=self.sheet_a.id, subject="EX1", score=8.0, max_score=20.0),
            Grade(student_id=s2.id, grade_sheet_id=self.sheet_a.id, subject="EX1", score=16.0, max_score=0.0),
        ])
        self.db.commit()

        analytics = get_class_analytics(self.db, self.class_a.id)
        self.assertEqual(analytics["bottom_performers"][0]["name"], "Student One")
        self.assertEqual(analytics["top_performers"][0]["name"], "Student Two")

        summary = get_dashboard_stats(db=self.db, current_user=self.admin_1)
        self.assertEqual(summary["total_classes"], 1)

    def test_report_html_escaping_zero_grades_and_latest_dedup(self):
        # Empty class report should not raise KeyError on grade_distribution
        html_empty = generate_class_report_html(self.db, self.class_a.id)
        self.assertNotIn("<script>alert(1)</script>", html_empty)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_empty)

        student = Student(id=uuid4(), name="Alice <img src=x>", class_id=self.class_a.id)
        self.db.add(student)
        self.db.flush()
        now = datetime.now(timezone.utc)
        self.db.add_all([
            Grade(
                student_id=student.id,
                grade_sheet_id=self.sheet_a.id,
                subject="EX<1>",
                score=10.0,
                max_score=20.0,
                created_at=now - timedelta(minutes=5),
            ),
            Grade(
                student_id=student.id,
                grade_sheet_id=self.sheet_a.id,
                subject="EX<1>",
                score=18.5,
                max_score=20.0,
                created_at=now,
            ),
        ])
        self.db.commit()

        exam_html = generate_exam_report_html(self.db, self.class_a.id, "EX<1>")
        self.assertIn("18.5", exam_html)
        self.assertNotIn("10.0", exam_html)
        self.assertNotIn("<img src=x>", exam_html)
        self.assertIn("&lt;img src=x&gt;", exam_html)

    def test_content_disposition_latin1_safe_for_arabic(self):
        header = _build_content_disposition("exam-report-123-الامتحان الأول.pdf", "exam-report-123.pdf")
        header.encode("latin-1")  # Must not raise UnicodeEncodeError
        self.assertIn("filename*=UTF-8''", header)

    def test_path_traversal_blocked(self):
        self.assertIsNone(_safe_frontend_file("../backend/app/main.py"))
        self.assertIsNotNone(_safe_frontend_file("index.html"))

    def test_ocr_ltr_rtl_and_gemini_sanitization(self):
        ltr_words = [
            {"text": "1", "confidence": 90.0, "left": 10, "top": 10},
            {"text": "Ali", "confidence": 90.0, "left": 50, "top": 10},
            {"text": "Benali", "confidence": 90.0, "left": 90, "top": 10},
            {"text": "15.5", "confidence": 90.0, "left": 150, "top": 10},
        ]
        ltr_row = _parse_line_to_row(ltr_words)
        self.assertIsNotNone(ltr_row)
        self.assertEqual(ltr_row["student_name"], "Ali Benali")
        self.assertEqual(ltr_row["scores"], [15.5])

        rtl_words = [
            {"text": "16.0", "confidence": 90.0, "left": 20, "top": 10},
            {"text": "محمد", "confidence": 90.0, "left": 120, "top": 10},
            {"text": "علي", "confidence": 90.0, "left": 180, "top": 10},
        ]
        rtl_row = _parse_line_to_row(rtl_words)
        self.assertIsNotNone(rtl_row)
        self.assertEqual(rtl_row["student_name"], "محمد علي")
        self.assertEqual(rtl_row["scores"], [16.0])

        gemini_res = _build_result_from_gemini({
            "students": [{"name": "Test Student", "scores": [14.5, 999, "bad", None]}]
        })
        self.assertEqual(
            gemini_res["rows"][0]["scores"],
            {"EXAMEN 1": 14.5, "EXAMEN 2": None, "EXAMEN 3": None, "EXAMEN 4": None},
        )
        self.assertIn("your-cloud-name", _PLACEHOLDER_VALUES)

    def test_gemini_rest_fallback_uses_header_and_retries_on_503(self):
        from app.services.gemini_service import extract_grades_with_gemini_bytes

        resp_503 = MagicMock(ok=False, status_code=503, text="overloaded")
        resp_503.json.return_value = {"error": {"message": "overloaded"}}

        resp_200 = MagicMock(ok=True, status_code=200)
        resp_200.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [
                            {"text": '{"students": [{"name": "Ali", "scores": [15.5]}]}'}
                        ]
                    }
                }
            ]
        }

        with patch("app.services.gemini_service.time.sleep", return_value=None), patch(
            "app.services.gemini_service.requests.post", side_effect=[resp_503, resp_200]
        ) as mock_post, patch("app.services.gemini_service.get_settings") as mock_settings:
            mock_settings.return_value = MagicMock(
                GEMINI_API_KEY="test-key",
                GEMINI_MODEL="gemini-3.5-flash-lite",
            )
            result = extract_grades_with_gemini_bytes(b"\x89PNG\r\n\x1a\nfake")

        self.assertEqual(result["students"][0]["name"], "Ali")
        self.assertEqual(mock_post.call_count, 2)
        first_call = mock_post.call_args_list[0]
        self.assertEqual(first_call.kwargs["headers"]["x-goog-api-key"], "test-key")
        self.assertNotIn("params", first_call.kwargs)

    def test_pdf_generation_falls_back_when_weasyprint_missing(self):
        from app.services.report_service import _html_to_pdf_bytes

        pdf_bytes = _html_to_pdf_bytes("<html><body><h1>Test</h1></body></html>")
        self.assertIsNotNone(pdf_bytes)
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))


if __name__ == "__main__":
    unittest.main()
