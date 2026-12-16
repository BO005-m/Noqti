import re
import os
import shutil
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
import pytesseract

from ..config import get_settings

TESSERACT_LANG = "ara+fra+eng"
TESSERACT_CONFIG = "--oem 3 --psm 6"

HEADER_KEYWORDS = {
    "الاسم", "النقطة", "الدرجة", "رقم", "المجموع", "الاسم والنسب",
    "nom", "note", "name", "grade", "score", "total", "moyenne",
    "prénom", "prenom", "eleve", "élève", "student", "examen",
    "séquence", "sequence", "résultats", "resultats", "liste",
    "n°", "no", "num", "numéro", "numero",
}

GRADE_PATTERN = re.compile(r"^\d{1,2}(?:[.,]\d+)?$")

_WINDOWS_TESSERACT_PATHS = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
)


def _configure_tesseract() -> None:
    for path in _WINDOWS_TESSERACT_PATHS:
        if os.path.exists(path):
            pytesseract.pytesseract.tesseract_cmd = path
            return
    if shutil.which("tesseract"):
        return


_configure_tesseract()


def _decode_image(image_bytes: bytes) -> np.ndarray:
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Impossible de décoder l'image. Utilisez JPG ou PNG.")
    return img


def _scale_up(gray: np.ndarray) -> np.ndarray:
    height, width = gray.shape
    if max(height, width) >= 1500:
        return gray
    scale = 1500 / max(height, width)
    return cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)


def _preprocess_adaptive(img: np.ndarray) -> np.ndarray:
    gray = _scale_up(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
    return cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 15, 4
    )


def _preprocess_otsu(img: np.ndarray) -> np.ndarray:
    gray = _scale_up(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return binary


def _run_ocr(image: np.ndarray) -> dict:
    return pytesseract.image_to_data(
        image,
        lang=TESSERACT_LANG,
        config=TESSERACT_CONFIG,
        output_type=pytesseract.Output.DICT,
    )


def _group_lines(ocr_data: dict) -> Dict[Tuple[int, int, int], List[dict]]:
    lines: Dict[Tuple[int, int, int], List[dict]] = {}
    for i in range(len(ocr_data["text"])):
        text = ocr_data["text"][i].strip()
        confidence = float(ocr_data["conf"][i])
        if not text or confidence < 0:
            continue
        key = (
            ocr_data["block_num"][i],
            ocr_data["par_num"][i],
            ocr_data["line_num"][i],
        )
        lines.setdefault(key, []).append(
            {
                "text": text,
                "confidence": confidence,
                "left": ocr_data["left"][i],
                "top": ocr_data["top"][i],
            }
        )
    return lines


def _is_header(text: str) -> bool:
    lowered = text.lower()
    return any(keyword in lowered for keyword in HEADER_KEYWORDS)


def _clean_token(token: str) -> str:
    """Supprimer les caractères parasites liés aux bordures de tableau."""
    # Enlever les | et autres caractères de bordure
    cleaned = re.sub(r"[|\\/_—–-]+", "", token).strip()
    return cleaned


def _parse_score(token: str) -> Optional[float]:
    normalized = token.replace(",", ".")
    if not GRADE_PATTERN.match(normalized):
        return None
    score = float(normalized)
    if 0 <= score <= 20:
        return score
    return None


def _parse_line_to_row(words: List[dict]) -> Optional[dict]:
    words = sorted(words, key=lambda item: item["left"])
    confidences = [word["confidence"] for word in words if word["confidence"] >= 0]

    # Nettoyer les tokens et supprimer ceux qui sont vides après nettoyage
    cleaned_words = []
    for word in words:
        cleaned = _clean_token(word["text"])
        if cleaned:
            cleaned_words.append({**word, "text": cleaned})

    if not cleaned_words:
        return None

    tokens = [w["text"] for w in cleaned_words]

    # Ignorer le numéro de ligne au début (LTR) ou à la fin (RTL)
    if tokens and tokens[0].isdigit() and len(tokens[0]) <= 2 and len(tokens) > 2:
        tokens = tokens[1:]
    elif tokens and tokens[-1].isdigit() and len(tokens[-1]) <= 2 and len(tokens) > 2:
        tokens = tokens[:-1]

    if not tokens:
        return None

    # Détecter l'orientation : LTR (nom à gauche, notes à droite) ou RTL (notes à gauche, nom à droite)
    name_tokens = []
    scores = []
    first_is_score = _parse_score(tokens[0]) is not None

    if first_is_score:
        # Format RTL : notes d'abord (de gauche à droite), puis nom à droite
        found_name = False
        for token in tokens:
            parsed = _parse_score(token)
            if parsed is not None and not found_name:
                scores.append(parsed)
            else:
                found_name = True
                if parsed is None:
                    name_tokens.append(token)
        # Remettre les scores dans l'ordre visuel droite->gauche si nécessaire? On conserve l'ordre détecté
    else:
        found_first_score = False
        for token in tokens:
            parsed = _parse_score(token)
            if parsed is not None:
                scores.append(parsed)
                found_first_score = True
            elif not found_first_score:
                name_tokens.append(token)

    if not scores or not name_tokens:
        return None

    student_name = " ".join(name_tokens).strip()

    # Rejeter les noms trop courts, purement numériques, ou qui sont des headers
    if not student_name or len(student_name) < 2:
        return None
    if student_name.isdigit():
        return None
    if _is_header(student_name):
        return None

    avg_confidence = round(sum(confidences) / len(confidences), 1) if confidences else 0.0

    return {
        "student_name": student_name,
        "scores": scores,           # toutes les notes de la ligne [15.5, 14.0, 16.0]
        "score": scores[0],         # première note (compatibilité)
        "confidence": avg_confidence,
    }


def _extract_rows(ocr_data: dict) -> List[dict]:
    rows: List[dict] = []
    for words in _group_lines(ocr_data).values():
        row = _parse_line_to_row(words)
        if row:
            rows.append(row)
    return rows


def _raw_text_from_lines(ocr_data: dict) -> str:
    lines = _group_lines(ocr_data)
    ordered = sorted(lines.items(), key=lambda item: min(word["top"] for word in item[1]))
    return "\n".join(
        " ".join(word["text"] for word in sorted(words, key=lambda w: w["left"]))
        for _, words in ordered
    )


def _detect_exam_count(rows: List[dict]) -> int:
    """Détecter le nombre maximum de colonnes de notes parmi toutes les lignes."""
    if not rows:
        return 1
    return max(len(row["scores"]) for row in rows)


def _build_result(rows: List[dict], raw_text: str) -> Dict[str, Any]:
    exam_count = _detect_exam_count(rows)

    # Construire les noms de colonnes dynamiquement
    exam_labels = [f"EXAMEN {i + 1}" for i in range(exam_count)]

    structured_rows = []
    for row in rows:
        entry = {
            "student_name": row["student_name"],
            "confidence": row["confidence"],
            "scores": {},  # ex: {"EXAMEN 1": 15.5, "EXAMEN 2": 14.0, "EXAMEN 3": 16.0}
        }
        for i, label in enumerate(exam_labels):
            if i < len(row["scores"]):
                entry["scores"][label] = row["scores"][i]
            else:
                entry["scores"][label] = None  # note manquante pour cet étudiant
        structured_rows.append(entry)

    # Champ "data" pour la compatibilité avec le frontend actuel
    data = [
        {
            "text": f"{row['student_name']} — " + ", ".join(
                f"{k}: {v}" for k, v in row["scores"].items() if v is not None
            ),
            "confidence": row["confidence"],
        }
        for row in structured_rows
    ]

    confidences = [row["confidence"] for row in rows if row["confidence"] > 0]
    overall_confidence = round(sum(confidences) / len(confidences), 1) if confidences else 0.0

    return {
        "success": True,
        "rows": structured_rows,        # données structurées avec toutes les notes
        "exam_labels": exam_labels,     # ["EXAMEN 1", "EXAMEN 2", "EXAMEN 3"]
        "exam_count": exam_count,       # 3
        "data": data,                   # compatibilité frontend
        "raw_text": raw_text,
        "overall_confidence": overall_confidence,
        "total_extracted_items": len(structured_rows),
        "source": "tesseract",
    }


def _sanitize_gemini_score(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return None
    if 0 <= numeric <= 20:
        return round(numeric, 2)
    return None


def _build_result_from_gemini(gemini_data: dict) -> Dict[str, Any]:
    """Convertit la sortie JSON de Gemini vers le même format que _build_result()."""
    students = gemini_data.get("students", [])
    if not students:
        raise ValueError("Gemini n'a retourné aucun étudiant")

    exam_count = max((len(s.get("scores", [])) for s in students), default=0)
    if exam_count == 0:
        raise ValueError("Gemini n'a retourné aucune note")

    exam_labels = [f"EXAMEN {i + 1}" for i in range(exam_count)]

    structured_rows = []
    for s in students:
        name = (s.get("name") or "").strip()
        if not name:
            continue
        raw_scores = s.get("scores", [])
        entry = {
            "student_name": name,
            "confidence": 95.0,  # confiance fixe pour Gemini (pas de score natif)
            "scores": {},
        }
        for i, label in enumerate(exam_labels):
            raw_val = raw_scores[i] if i < len(raw_scores) else None
            entry["scores"][label] = _sanitize_gemini_score(raw_val)
        structured_rows.append(entry)

    if not structured_rows:
        raise ValueError("Aucune ligne étudiant valide après nettoyage")

    data = [
        {
            "text": f"{row['student_name']} — " + ", ".join(
                f"{k}: {v}" for k, v in row["scores"].items() if v is not None
            ),
            "confidence": row["confidence"],
        }
        for row in structured_rows
    ]

    return {
        "success": True,
        "rows": structured_rows,
        "exam_labels": exam_labels,
        "exam_count": exam_count,
        "data": data,
        "raw_text": "",  # Gemini ne fournit pas de texte brut ligne par ligne
        "overall_confidence": 95.0,
        "total_extracted_items": len(structured_rows),
        "source": "gemini",
    }


def process_grade_sheet(image_bytes: bytes) -> Dict[str, Any]:
    """Process a grade sheet image and extract student/score rows.

    Ordre de traitement :
    1. Gemini AI (si clé configurée) - plus précis sur tableaux complexes
    2. Tesseract OCR (fallback automatique en cas d'échec de Gemini)
    """

    # --- Tentative 1 : Gemini AI ---
    gemini_error: Optional[str] = None
    if get_settings().GEMINI_API_KEY:
        try:
            from .gemini_service import extract_grades_with_gemini_bytes

            gemini_data = extract_grades_with_gemini_bytes(image_bytes)
            return _build_result_from_gemini(gemini_data)
        except Exception as exc:
            gemini_error = str(exc)
            print(f"Gemini extraction a échoué, fallback Tesseract : {exc}")

    # --- Tentative 2 : Tesseract OCR (fallback) ---
    try:
        img = _decode_image(image_bytes)
        best_rows: List[dict] = []
        best_raw_text = ""

        for preprocess in (_preprocess_adaptive, _preprocess_otsu):
            try:
                processed = preprocess(img)
                ocr_data = _run_ocr(processed)
                rows = _extract_rows(ocr_data)
                raw_text = _raw_text_from_lines(ocr_data)
                if len(rows) > len(best_rows):
                    best_rows = rows
                    best_raw_text = raw_text
            except Exception:
                continue

        if not best_rows:
            gray = _scale_up(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
            ocr_data = _run_ocr(gray)
            best_rows = _extract_rows(ocr_data)
            best_raw_text = _raw_text_from_lines(ocr_data)

        if not best_rows:
            gray = _scale_up(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
            fallback_text = pytesseract.image_to_string(
                gray, lang=TESSERACT_LANG, config=TESSERACT_CONFIG
            ).strip()
            return {
                "success": False,
                "message": "Aucune note extraite. Vérifiez la qualité et l'orientation de l'image.",
                "rows": [],
                "exam_labels": [],
                "exam_count": 0,
                "data": [],
                "raw_text": fallback_text or best_raw_text,
                "overall_confidence": 0,
                "total_extracted_items": 0,
            }

        return _build_result(best_rows, best_raw_text)

    except Exception as exc:
        message = str(exc)
        if "tesseract" in message.lower():
            if gemini_error:
                message = (
                    f"Gemini OCR a échoué ({gemini_error}) et Tesseract OCR n'est pas installé."
                )
            else:
                message = (
                    "Tesseract OCR n'est pas installé. "
                    "Installez-le (Windows: https://github.com/UB-Mannheim/tesseract/wiki) "
                    "ou configurez GEMINI_API_KEY."
                )
        elif gemini_error:
            message = f"Gemini OCR ({gemini_error}) / Tesseract ({message})"
        print(f"OCR Service Error: {exc}")
        return {
            "success": False,
            "message": message,
            "rows": [],
            "exam_labels": [],
            "exam_count": 0,
            "data": [],
            "raw_text": "",
            "overall_confidence": 0,
            "total_extracted_items": 0,
        }


def parse_grade_sheet(image_bytes: bytes) -> Dict[str, Any]:
    """Alias kept for tests and backward compatibility."""
    return process_grade_sheet(image_bytes)


def extract_text_from_image(image_bytes: bytes) -> str:
    """Extract plain text from an image without structured parsing."""
    img = _decode_image(image_bytes)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return pytesseract.image_to_string(gray, lang=TESSERACT_LANG, config=TESSERACT_CONFIG)