from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, Any, List, Optional
from uuid import UUID
from ..models.class_ import Class
from ..models.student import Student
from ..models.grade import Grade
from ..models.grade_sheet import GradeSheet, GradeSheetStatus
from ..models.user import User, Role


def get_class_exam_labels(db: Session, class_id: UUID) -> List[str]:
    # Get all unique exam/subject labels from a class
    exams = db.query(Grade.subject).join(GradeSheet).filter(
        GradeSheet.class_id == class_id,
        Grade.subject.isnot(None)
    ).distinct().all()
    return [e[0] for e in exams if e[0]]


def get_exam_analytics(db: Session, class_id: UUID, exam_label: str) -> Dict[str, Any]:
    # Get all grades for this class and specific exam
    grades = (
        db.query(Grade, Student)
        .join(GradeSheet)
        .join(Student, Student.id == Grade.student_id)
        .filter(
            GradeSheet.class_id == class_id,
            Grade.subject == exam_label,
            Grade.score.isnot(None)
        )
        .all()
    )
    
    if not grades:
        return {
            "exam_label": exam_label,
            "total_students": 0,
            "average": 0.0,
            "max_score": {"score": 0.0, "student_name": ""},
            "min_score": {"score": 0.0, "student_name": ""},
            "success_rate": 0.0,
            "distribution": {
                "0-5": 0,
                "5-10": 0,
                "10-15": 0,
                "15-20": 0
            }
        }

    scores = [g.score for g, s in grades]
    total_students = len(scores)
    
    # Calculate basic stats
    average = round(sum(scores)/total_students, 2)
    max_score_val = max(scores)
    min_score_val = min(scores)
    
    # Find students with max and min scores
    max_student = None
    min_student = None
    for g, s in grades:
        if g.score == max_score_val and not max_student:
            max_student = s.name
        if g.score == min_score_val and not min_student:
            min_student = s.name
        if max_student and min_student:
            break
    
    # Calculate success rate (>=10)
    success_count = sum(1 for s in scores if s >=10)
    success_rate = round((success_count / total_students) * 100, 2)
    
    # Calculate distribution as requested
    distribution = {
        "0-5": 0,
        "5-10":0,
        "10-15":0,
        "15-20":0
    }
    for s in scores:
        if s <5:
            distribution["0-5"] +=1
        elif s <10:
            distribution["5-10"] +=1
        elif s <15:
            distribution["10-15"] +=1
        else:
            distribution["15-20"] +=1

    return {
        "exam_label": exam_label,
        "total_students": total_students,
        "average": average,
        "max_score": {"score": round(max_score_val,2), "student_name": max_student},
        "min_score": {"score": round(min_score_val,2), "student_name": min_student},
        "success_rate": success_rate,
        "distribution": distribution
    }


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
        if not grade.max_score or grade.max_score <= 0:
            continue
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
    
    sorted_desc = sorted(student_avg, key=lambda x: x[2], reverse=True)
    sorted_asc = sorted(student_avg, key=lambda x: x[2])

    return {
        "class_id": class_id,
        "total_students": len(set(g.student_id for g in grades)),
        "total_grades": len(grades),
        "average_score": round(average_score, 2),
        "grade_distribution": grade_distribution,
        "top_performers": [
            {"id": s[0], "name": s[1], "avg_score": round(s[2], 2)}
            for s in sorted_desc[:5]
        ],
        "bottom_performers": [
            {"id": s[0], "name": s[1], "avg_score": round(s[2], 2)}
            for s in sorted_asc[:5]
        ]
    }


def get_class_analytics_detailed(db: Session, class_id: UUID) -> Dict[str, Any]:
    # For Task 2: detailed analytics per exam + top5 students overall
    exam_labels = get_class_exam_labels(db, class_id)
    exams_data = []
    for label in exam_labels:
        exams_data.append(get_exam_analytics(db, class_id, label))
    
    # Get top 5 students by overall average (all exams)
    student_avg = db.query(
        Student.id,
        Student.name,
        func.avg(Grade.score).label('avg_score')
    ).join(Grade).join(GradeSheet).filter(
        GradeSheet.class_id == class_id
    ).group_by(Student.id, Student.name).all()

    sorted_students = sorted(student_avg, key=lambda x: x[2], reverse=True)
    top5 = [
        {"id": s[0], "name": s[1], "avg_score": round(s[2],2)}
        for s in sorted_students[:5]
    ]

    return {
        "class_id": class_id,
        "exams": exams_data,
        "top_performers": top5
    }


def get_dashboard_summary(db: Session, current_user: User) -> Dict[str, Any]:
    query = db.query(Class)
    if current_user.role == Role.SUPER_ADMIN:
        pass
    elif current_user.role == Role.ADMIN and current_user.school_id:
        query = query.filter(Class.school_id == current_user.school_id)
    else:
        query = query.filter(Class.teacher_id == current_user.id)

    classes = query.all()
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
        GradeSheet.status == GradeSheetStatus.VALIDATED
    ).count()

    return {
        "total_classes": len(classes),
        "total_students": total_students,
        "processed_sheets": processed_sheets
    }
