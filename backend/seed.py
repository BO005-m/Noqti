from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.school import School
from app.models.class_ import Class
from app.models.student import Student
from app.models.grade_sheet import GradeSheet, GradeSheetStatus
from app.models.grade import Grade
from app.utils.security import get_password_hash
from datetime import datetime, UTC
import uuid

def init_db():
    # Create all tables if not present
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Test School
        test_school = db.query(School).filter(School.name == "مدرسة الاختبار").first()
        if not test_school:
            test_school = School(
                id=uuid.uuid4(),
                name="مدرسة الاختبار"
            )
            db.add(test_school)
            db.commit()
            db.refresh(test_school)
        
        # Test User
        test_user = db.query(User).filter(User.email == "test@noqti.com").first()
        if not test_user:
            test_user = User(
                id=uuid.uuid4(),
                name="مستخدم الاختبار",
                email="test@noqti.com",
                password_hash=get_password_hash("123456")
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
        
        # Test Class
        test_class = db.query(Class).filter(Class.name == "الصف العاشر A").first()
        if not test_class:
            test_class = Class(
                id=uuid.uuid4(),
                name="الصف العاشر A",
                school_id=test_school.id,
                teacher_id=test_user.id,
                academic_year="2025-2026"
            )
            db.add(test_class)
            db.commit()
            db.refresh(test_class)
        
        # Test Students
        student_names = ["أحمد محمد", "فاطمة علي", "عمر حسن", "سارة يوسف", "يوسف خالد"]
        students = []
        for name in student_names:
            student = db.query(Student).filter(
                Student.name == name,
                Student.class_id == test_class.id
            ).first()
            if not student:
                student = Student(
                    id=uuid.uuid4(),
                    name=name,
                    class_id=test_class.id
                )
                db.add(student)
                db.commit()
                db.refresh(student)
            students.append(student)
        
        # Test Grade Sheet
        test_grade_sheet = db.query(GradeSheet).filter(
            GradeSheet.class_id == test_class.id,
            GradeSheet.uploaded_by == test_user.id
        ).first()
        if not test_grade_sheet:
            extracted_data = {
                "success": True,
                "rows": [
                    {"student_name": "أحمد محمد", "scores": {"EXAMEN 1": 16.5, "EXAMEN 2": 14.0}, "confidence": 92.0},
                    {"student_name": "فاطمة علي", "scores": {"EXAMEN 1": 18.0, "EXAMEN 2": 19.0}, "confidence": 95.0},
                    {"student_name": "عمر حسن", "scores": {"EXAMEN 1": 12.0, "EXAMEN 2": 10.5}, "confidence": 88.0},
                    {"student_name": "سارة يوسف", "scores": {"EXAMEN 1": 15.5, "EXAMEN 2": 17.0}, "confidence": 91.0},
                    {"student_name": "يوسف خالد", "scores": {"EXAMEN 1": 9.0, "EXAMEN 2": 11.0}, "confidence": 85.0}
                ],
                "exam_labels": ["EXAMEN 1", "EXAMEN 2"],
                "exam_count": 2,
                "data": [],
                "raw_text": "Test data",
                "overall_confidence": 90.2,
                "total_extracted_items": 5,
                "source": "test"
            }
            test_grade_sheet = GradeSheet(
                id=uuid.uuid4(),
                class_id=test_class.id,
                uploaded_by=test_user.id,
                image_url="https://placehold.co/600x400?text=Test+Grade+Sheet",
                status=GradeSheetStatus.VALIDATED,
                extracted_data=extracted_data,
                created_at=datetime.now(UTC)
            )
            db.add(test_grade_sheet)
            db.commit()
            db.refresh(test_grade_sheet)
            
            # Add test grades for this sheet
            for student in students:
                # Find the row for this student in extracted_data
                for row in extracted_data["rows"]:
                    if row["student_name"] == student.name:
                        for subject, score in row["scores"].items():
                            grade = Grade(
                                id=uuid.uuid4(),
                                student_id=student.id,
                                grade_sheet_id=test_grade_sheet.id,
                                subject=subject,
                                score=score,
                                max_score=20.0
                            )
                            db.add(grade)
                        break
            db.commit()
        
        print("Database seeded successfully!")
        print(f"Test user email: test@noqti.com")
        print(f"Test user password: 123456")
        print(f"Test class ID: {test_class.id}")
        print(f"Test grade sheet ID: {test_grade_sheet.id}")
        
    except Exception as e:
        print(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
