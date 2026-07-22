from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks, Form
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from pydantic import BaseModel
from uuid import UUID
from ..database import get_db
from ..models.user import User
from ..models.class_ import Class
from ..models.grade_sheet import GradeSheet, GradeSheetStatus
from ..models.student import Student
from ..models.grade import Grade
from ..schemas.grade_sheet import GradeSheetCreate, GradeSheetUpdate, GradeSheetResponse
from ..utils.dependencies import get_current_active_user
from ..services.cloudinary_service import upload_image_from_bytes
from ..services.ocr_service import process_grade_sheet

router = APIRouter(prefix="/grade-sheets", tags=["Grade Sheets"])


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


@router.get("/", response_model=List[GradeSheetResponse])
def get_grade_sheets(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade_sheets = db.query(GradeSheet).offset(skip).limit(limit).all()
    return grade_sheets


@router.post("/upload", response_model=GradeSheetResponse, status_code=status.HTTP_201_CREATED)
async def upload_grade_sheet(
    class_id: UUID = Form(...),
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Lire le contenu du fichier
    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(status_code=400, detail="Le fichier est vide")

    content_type = file.content_type or ""
    if not content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Seules les images (JPG, PNG) sont acceptées")

    class_ = db.query(Class).filter(Class.id == class_id).first()
    if not class_:
        raise HTTPException(status_code=404, detail="Classe introuvable")

    # Upload vers Cloudinary
    image_url = upload_image_from_bytes(image_bytes)
    if not image_url:
        image_url = f"https://placehold.co/600x400?text=Uploaded+Image"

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
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")
    return grade_sheet


@router.get("/{grade_sheet_id}/grades", response_model=List[dict])
def get_grade_sheet_grades(
    grade_sheet_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Retourner toutes les notes sauvegardées pour une feuille donnée."""
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")

    grades = db.query(Grade).filter(Grade.grade_sheet_id == grade_sheet_id).all()

    # Grouper par étudiant pour une réponse claire
    result = {}
    for grade in grades:
        student = db.query(Student).filter(Student.id == grade.student_id).first()
        student_name = student.name if student else "Inconnu"

        if student_name not in result:
            result[student_name] = {
                "student_id": str(grade.student_id),
                "student_name": student_name,
                "scores": {}
            }
        result[student_name]["scores"][grade.subject] = grade.score

    return list(result.values())


@router.put("/{grade_sheet_id}", response_model=GradeSheetResponse)
def update_grade_sheet(
    grade_sheet_id: UUID,
    grade_sheet_data: GradeSheetUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")

    update_data = grade_sheet_data.dict(exclude_unset=True)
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
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")
    db.delete(grade_sheet)
    db.commit()
    return None


# --- FEATURE 1: VALIDATION & EDITING ---

class GradeRowUpdate(BaseModel):
    student_name: str
    scores: Dict[str, float]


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
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")

    # Mettre à jour extracted_data avec les nouvelles lignes
    extracted_data = grade_sheet.extracted_data or {}
    extracted_data["rows"] = [row.dict() for row in request.rows]
    grade_sheet.extracted_data = extracted_data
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
    grade_sheet = db.query(GradeSheet).filter(GradeSheet.id == grade_sheet_id).first()
    if not grade_sheet:
        raise HTTPException(status_code=404, detail="Grade sheet not found")

    extracted_data = grade_sheet.extracted_data or {}
    if not extracted_data.get("rows"):
        raise HTTPException(status_code=400, detail="Aucune note à valider")

    # Vérifier toutes les notes (0-20)
    for row in extracted_data["rows"]:
        for subject, score in row.get("scores", {}).items():
            if score is not None and (score < 0 or score > 20):
                raise HTTPException(status_code=400, detail=f"Note invalide pour {row['student_name']}: {score}")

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
    sheets = db.query(GradeSheet).filter(
        GradeSheet.class_id == class_id,
        GradeSheet.status == GradeSheetStatus.VALIDATED
    ).all()
    return sheets