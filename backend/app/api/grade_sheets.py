from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks, Form
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.orm.attributes import flag_modified
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, field_validator
from uuid import UUID
from ..database import get_db
from ..models.user import User, Role
from ..models.class_ import Class
from ..models.grade_sheet import GradeSheet, GradeSheetStatus
from ..models.student import Student
from ..models.grade import Grade
from ..schemas.grade_sheet import (
    GradeSheetUpdate, GradeSheetResponse, GradeSheetListItem
)
from ..utils.dependencies import (
    get_current_active_user,
    get_authorized_class,
    get_authorized_grade_sheet,
)
from ..services.cloudinary_service import upload_image_from_bytes
from ..services.ocr_service import process_grade_sheet

router = APIRouter(prefix="/grade-sheets", tags=["Grade Sheets"])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/jpg", "image/png", "image/webp"}


def _count_exams_in_grade_sheet(extracted_data: Dict[str, Any] | None, db: Session, grade_sheet_id: UUID) -> int:
    """
    Compte le nombre d'examens distincts présents dans une feuille.
    On regarde d'abord dans extracted_data si c'est disponible, sinon dans la table grades.
    """
    # Méthode 1 : Compter depuis extracted_data
    if extracted_data:
        exams = set()
        for row in extracted_data.get("rows", []):
            for subject in (row.get("scores") or {}).keys():
                exams.add(subject)
        if exams:
            return len(exams)
    
    # Méthode 2 : Compter depuis la table grades
    grades = db.query(Grade.subject).filter(
        Grade.grade_sheet_id == grade_sheet_id
    ).distinct().all()
    return len(grades) or 0


def _save_grades_to_db(db, grade_sheet: GradeSheet, extracted_data: dict) -> None:
    """
    Après OCR réussi, créer/retrouver les étudiants et sauvegarder leurs notes.
    
    Structure de extracted_data["rows"] :
    [
        {
            "student_name": "ABDELLAHI, Sarah",
            "scores": {"EXAMEN 1": 15.5, "EXAMEN 2": 14.0, "EXAMEN 3": 16.0},
            "confidence": 72.3
        },
        ...
    ]
    """
    rows = extracted_data.get("rows", [])
    if not rows:
        return

    for row in rows:
        student_name = row.get("student_name", "").strip()
        scores = row.get("scores", {})

        if not student_name or not scores:
            continue

        # Retrouver l'étudiant par nom dans la classe, ou le créer s'il n'existe pas
        student = db.query(Student).filter(
            Student.class_id == grade_sheet.class_id,
            Student.name == student_name
        ).first()

        if not student:
            student = Student(
                class_id=grade_sheet.class_id,
                name=student_name
            )
            db.add(student)
            db.flush()  # pour obtenir l'id sans commit

        # Supprimer les anciennes notes de cet étudiant pour cette feuille
        # (évite les doublons si on retraite la même feuille)
        db.query(Grade).filter(
            Grade.student_id == student.id,
            Grade.grade_sheet_id == grade_sheet.id
        ).delete()

        # Créer une ligne Grade pour chaque examen
        for subject, score in scores.items():
            if score is None:
                continue
            grade = Grade(
                student_id=student.id,
                grade_sheet_id=grade_sheet.id,
                subject=subject,       # ex: "EXAMEN 1"
                score=score,           # ex: 15.5
                max_score=20.0         # valeur par défaut /20
            )
            db.add(grade)

    db.commit()


def process_grade_sheet_background(grade_sheet_id: UUID, image_bytes: bytes):
    try:
        from ..database import SessionLocal
        db = SessionLocal()
        try:
            grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
            if grade_sheet:
                grade_sheet.status = GradeSheetStatus.PROCESSING
                db.commit()

                extracted_data = process_grade_sheet(image_bytes)
                grade_sheet.extracted_data = extracted_data

                if extracted_data.get("success"):
                    # Ne pas valider automatiquement, attendre l'utilisateur
                    grade_sheet.status = GradeSheetStatus.UPLOADED
                else:
                    grade_sheet.status = GradeSheetStatus.ERROR

                db.commit()
        finally:
            db.close()
    except Exception as e:
        print(f"Background processing error: {e}")
        from ..database import SessionLocal
        db = SessionLocal()
        try:
            grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
            if grade_sheet:
                grade_sheet.status = GradeSheetStatus.ERROR
                db.commit()
        finally:
            db.close()


@router.get("/", response_model=List[GradeSheetListItem])
def get_grade_sheets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Liste toutes les feuilles accessibles par l'utilisateur connecté,
    avec le nom de la classe, le nombre d'examens extraits, etc.
    """
    query = db.query(GradeSheet).options(joinedload(GradeSheet.class_)).join(
        Class, GradeSheet.class_id == Class.id
    )
    if current_user.role == Role.SUPER_ADMIN:
        pass
    elif current_user.role == Role.ADMIN and current_user.school_id:
        query = query.filter(Class.school_id == current_user.school_id)
    else:
        query = query.filter(Class.teacher_id == current_user.id)

    grade_sheets = query.order_by(
        GradeSheet.created_at.desc()
    ).offset(skip).limit(limit).all()

    result = []
    for gs in grade_sheets:
        class_name = gs.class_.name if gs.class_ else "Classe inconnue"
        exam_count = _count_exams_in_grade_sheet(gs.extracted_data, db, gs.id)

        result.append(GradeSheetListItem(
            id=gs.id,
            class_id=gs.class_id,
            class_name=class_name,
            uploaded_by=gs.uploaded_by,
            image_url=gs.image_url,
            status=gs.status,
            exam_count=exam_count,
            created_at=gs.created_at
        ))

    return result


@router.post("/upload", response_model=GradeSheetResponse, status_code=status.HTTP_201_CREATED)
async def upload_grade_sheet(
    class_id: UUID = Form(...),
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Seules les images (JPG, PNG, WEBP) sont acceptées"
        )

    image_bytes = await file.read(MAX_UPLOAD_BYTES + 1)
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Le fichier est vide")
    if len(image_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Le fichier dépasse la taille maximale autorisée (10 Mo)"
        )

    get_authorized_class(class_id, current_user, db)

    # Upload vers Cloudinary
    image_url = upload_image_from_bytes(image_bytes)
    if not image_url:
        image_url = "https://placehold.co/600x400?text=Uploaded+Image"

    # Créer la feuille de notes
    db_grade_sheet = GradeSheet(
        class_id=class_id,
        uploaded_by=current_user.id,
        image_url=image_url,
        status=GradeSheetStatus.UPLOADED
    )
    db.add(db_grade_sheet)
    db.commit()
    db.refresh(db_grade_sheet)

    # Traitement OCR en arrière-plan
    if background_tasks:
        background_tasks.add_task(
            process_grade_sheet_background,
            db_grade_sheet.id,
            image_bytes
        )

    return db_grade_sheet


@router.get("/{grade_sheet_id}", response_model=GradeSheetResponse)
def get_grade_sheet(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    return get_authorized_grade_sheet(grade_sheet_id, current_user, db)


@router.get("/{grade_sheet_id}/grades", response_model=List[dict])
def get_grade_sheet_grades(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Retourner toutes les notes sauvegardées pour une feuille donnée."""
    get_authorized_grade_sheet(grade_sheet_id, current_user, db)

    rows = (
        db.query(Grade, Student)
        .outerjoin(Student, Student.id == Grade.student_id)
        .filter(Grade.grade_sheet_id == grade_sheet_id)
        .all()
    )

    # Grouper par étudiant pour une réponse claire
    result = {}
    for grade, student in rows:
        student_id_str = str(grade.student_id)
        student_name = student.name if student else "Inconnu"

        if student_id_str not in result:
            result[student_id_str] = {
                "student_id": student_id_str,
                "student_name": student_name,
                "scores": {}
            }
        result[student_id_str]["scores"][grade.subject] = grade.score

    return list(result.values())


@router.put("/{grade_sheet_id}", response_model=GradeSheetResponse)
def update_grade_sheet(
    grade_sheet_id: UUID,
    grade_sheet_data: GradeSheetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade_sheet = get_authorized_grade_sheet(grade_sheet_id, current_user, db)

    update_data = grade_sheet_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(grade_sheet, field, value)

    db.commit()
    db.refresh(grade_sheet)
    return grade_sheet


@router.delete("/{grade_sheet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_grade_sheet(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Supprimer une feuille de notes et ses notes associées.
    NE PAS supprimer les étudiants s'ils ont d'autres notes dans d'autres feuilles.
    """
    grade_sheet = get_authorized_grade_sheet(grade_sheet_id, current_user, db)

    try:
        # 1. Récupérer les étudiants concernés par cette feuille (avant de supprimer les grades)
        student_ids_in_sheet = [
            g.student_id for g in db.query(Grade.student_id).filter(
                Grade.grade_sheet_id == grade_sheet_id
            ).distinct().all()
        ]

        # 2. Supprimer les notes (grades) associées à cette feuille
        db.query(Grade).filter(
            Grade.grade_sheet_id == grade_sheet_id
        ).delete(synchronize_session=False)

        # 3. Supprimer la feuille elle-même
        db.delete(grade_sheet)

        # 4. Nettoyer les étudiants orphelins (ceux qui n'ont plus AUCUNE note dans AUCUNE feuille)
        if student_ids_in_sheet:
            for student_id in student_ids_in_sheet:
                remaining_grades_count = db.query(Grade).filter(
                    Grade.student_id == student_id
                ).count()
                if remaining_grades_count == 0:
                    student = db.query(Student).filter(
                        Student.id == student_id
                    ).first()
                    if student:
                        db.delete(student)

        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erreur lors de la suppression / خطأ أثناء الحذف"
        )
    return None


# --- FEATURE 1: VALIDATION & EDITING ---

class GradeRowUpdate(BaseModel):
    student_name: str
    scores: Dict[str, Optional[float]]

    @field_validator("student_name")
    @classmethod
    def validate_student_name(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Le nom de l'étudiant ne peut pas être vide")
        return cleaned

    @field_validator("scores")
    @classmethod
    def validate_scores(cls, scores: Dict[str, Optional[float]]) -> Dict[str, Optional[float]]:
        for subject, score in scores.items():
            if score is not None and (score < 0 or score > 20):
                raise ValueError(f"Note invalide pour {subject}: {score} (doit être entre 0 et 20)")
        return scores


class SaveGradesRequest(BaseModel):
    rows: List[GradeRowUpdate]


@router.patch("/{grade_sheet_id}/grades", response_model=Dict[str, Any])
def update_grade_sheet_grades(
    grade_sheet_id: UUID,
    request: SaveGradesRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Mettre à jour les notes d'une feuille (après édition par l'utilisateur)
    """
    grade_sheet = get_authorized_grade_sheet(grade_sheet_id, current_user, db)

    # Assigner une nouvelle copie pour garantir la détection de modification JSON par SQLAlchemy
    extracted_data = dict(grade_sheet.extracted_data or {})
    extracted_data["rows"] = [row.model_dump() for row in request.rows]
    grade_sheet.extracted_data = extracted_data
    flag_modified(grade_sheet, "extracted_data")
    db.commit()

    return {"success": True, "message": "Notes mises à jour dans extracted_data"}


@router.post("/{grade_sheet_id}/validate", response_model=GradeSheetResponse)
def validate_grade_sheet(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Valider une feuille de notes et sauvegarder définitivement en base
    """
    grade_sheet = get_authorized_grade_sheet(grade_sheet_id, current_user, db)

    extracted_data = grade_sheet.extracted_data or {}
    if not extracted_data.get("rows"):
        raise HTTPException(status_code=400, detail="Aucune note à valider")

    # Vérifier toutes les notes (0-20)
    for row in extracted_data["rows"]:
        for subject, score in (row.get("scores") or {}).items():
            if score is not None:
                try:
                    numeric = float(score)
                except (TypeError, ValueError):
                    raise HTTPException(
                        status_code=400,
                        detail=f"Note invalide pour {row.get('student_name', '')}: {score}"
                    )
                if numeric < 0 or numeric > 20:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Note invalide pour {row.get('student_name', '')}: {score}"
                    )

    # Sauvegarder en base via la fonction existante
    _save_grades_to_db(db, grade_sheet, extracted_data)

    # Mettre à jour le statut
    grade_sheet.status = GradeSheetStatus.VALIDATED
    db.commit()
    db.refresh(grade_sheet)

    return grade_sheet


@router.get("/class/{class_id}/validated", response_model=List[GradeSheetResponse])
def get_validated_grade_sheets_for_class(
    class_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Récupérer toutes les feuilles validées pour une classe (pour Feature 2)"""
    get_authorized_class(class_id, current_user, db)
    sheets = db.query(GradeSheet).filter(
        GradeSheet.class_id == class_id,
        GradeSheet.status == GradeSheetStatus.VALIDATED
    ).all()
    return sheets