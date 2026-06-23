import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.config import get_settings
from app.database import SessionLocal, engine, Base
from app.models import (
    User, Role, School, Class, Student,
    GradeSheet, GradeSheetStatus, Grade,
    Upload, Report
)
from app.utils.security import get_password_hash
import uuid
from datetime import datetime


def seed_data():
    db = SessionLocal()

    try:
        print("🌱 Seeding database...")

        # Create School
        school = School(
            id=uuid.uuid4(),
            name="Noqti School",
            address="123 Main St",
            city="Rabat"
        )
        db.add(school)
        db.commit()

        # Create Users
        teacher = User(
            id=uuid.uuid4(),
            email="teacher@noqti.com",
            password_hash=get_password_hash("password123"),
            name="Ahmed Teacher",
            role=Role.TEACHER,
            school_id=school.id
        )
        admin = User(
            id=uuid.uuid4(),
            email="admin@noqti.com",
            password_hash=get_password_hash("admin123"),
            name="Noqti Admin",
            role=Role.ADMIN,
            school_id=school.id
        )
        db.add(teacher)
        db.add(admin)
        db.commit()

        # Create Class
        class1 = Class(
            id=uuid.uuid4(),
            name="10th Grade",
            school_id=school.id,
            teacher_id=teacher.id,
            academic_year="2025-2026"
        )
        db.add(class1)
        db.commit()

        # Create Students
        student_names = ["Ali", "Fatima", "Omar", "Sara", "Youssef"]
        students = []
        for name in student_names:
            student = Student(
                id=uuid.uuid4(),
                name=name,
                class_id=class1.id
            )
            students.append(student)
            db.add(student)
        db.commit()

        # Create Grade Sheet
        grade_sheet = GradeSheet(
            id=uuid.uuid4(),
            class_id=class1.id,
            uploaded_by=teacher.id,
            image_url="https://example.com/gradesheet.jpg",
            status=GradeSheetStatus.VALIDATED
        )
        db.add(grade_sheet)
        db.commit()

        # Create Grades
        subjects = ["Math", "Science", "Arabic", "French"]
        for student in students:
            for subject in subjects:
                from random import randint
                score = randint(10, 20)
                grade = Grade(
                    id=uuid.uuid4(),
                    student_id=student.id,
                    grade_sheet_id=grade_sheet.id,
                    subject=subject,
                    score=score,
                    max_score=20
                )
                db.add(grade)
        db.commit()

        # Create Upload
        upload = Upload(
            id=uuid.uuid4(),
            user_id=teacher.id,
            file_name="gradesheet.jpg",
            file_path="https://example.com/gradesheet.jpg",
            file_size="1.2MB",
            mime_type="image/jpeg"
        )
        db.add(upload)
        db.commit()

        # Create Report
        report = Report(
            id=uuid.uuid4(),
            user_id=teacher.id,
            class_id=class1.id,
            title="10th Grade Midterm Report",
            file_path="https://example.com/report.pdf",
            file_type="pdf"
        )
        db.add(report)
        db.commit()

        print("✅ Database seeded successfully!")
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_data()
