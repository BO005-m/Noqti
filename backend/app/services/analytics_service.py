from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any, List
from uuid import UUID
from ..models.class_ import Class
from ..models.student import Student
from ..models.grade import Grade
from ..models.grade_sheet import GradeSheet
from ..models.user import User


def get_class_analytics(db: Session, class_id: UUID) -> Dict[str, Any]:
    # Get all grades for the class
    grades = db.query(Grade).join(GradeSheet).filter(GradeSheet.class_id == class_id).all()
    
    if not grades:
        return {
            "class_id": class_id,
            "total_students": 0,
            "total_grades": 0,
            "average_score": 0,
            "grade_distribution": {},
            "top_performers": [],
            "bottom_performers": []
        }
    
    # Calculate stats
    total_scores = sum(g.score for g in grades)
    average_score = total_scores / len(grades) if grades else 0
    
    # Grade distribution (assuming max_score is usually 20)
    grade_distribution = {
        "16-20": 0,
        "12-15.9": 0,
        "10-11.9": 0,
        "0-9.9": 0
    }
    
    for grade in grades:
        percentage = (grade.score / grade.max_score) * 20
        if percentage >= 16:
            grade_distribution["16-20"] += 1
        elif percentage >= 12:
            grade_distribution["12-15.9"] += 1
        elif percentage >= 10:
            grade_distribution["10-11.9"] += 1
        else:
            grade_distribution["0-9.9"] += 1
    
    # Get students with their average scores
    student_avg = db.query(
        Student.id,
        Student.name,
        func.avg(Grade.score).label('avg_score')
    ).join(Grade).join(GradeSheet).filter(
        GradeSheet.class_id == class_id
    ).group_by(Student.id, Student.name).all()
    
    sorted_students = sorted(student_avg, key=lambda x: x[2], reverse=True)
    
    return {
        "class_id": class_id,
        "total_students": len(set(g.student_id for g in grades)),
        "total_grades": len(grades),
        "average_score": round(average_score, 2),
        "grade_distribution": grade_distribution,
        "top_performers": [
            {"id": s[0], "name": s[1], "avg_score": round(s[2], 2)}
            for s in sorted_students[:5]
        ],
        "bottom_performers": [
            {"id": s[0], "name": s[1], "avg_score": round(s[2], 2)}
            for s in sorted_students[-5:]
        ]
    }

def get_dashboard_summary(db: Session, current_user: User) -> Dict[str, Any]:
    classes = db.query(Class).filter(Class.teacher_id == current_user.id).all()
    class_ids = [c.id for c in classes]

    if not class_ids:
        return {
            "total_classes": 0,
            "total_students": 0,
            "processed_sheets": 0
        }

    total_students = db.query(Student).filter(Student.class_id.in_(class_ids)).count()

    processed_sheets = db.query(GradeSheet).filter(
        GradeSheet.class_id.in_(class_ids),
        GradeSheet.status == "VALIDATED"
    ).count()

    return {
        "total_classes": len(classes),
        "total_students": total_students,
        "processed_sheets": processed_sheets
    }
