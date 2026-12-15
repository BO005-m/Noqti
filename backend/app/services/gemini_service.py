import json
import re
from typing import Optional
from ..config import get_settings

PROMPT = """
Tu es un assistant qui extrait des notes scolaires depuis une image de feuille de notes.
Analyse l'image et retourne UNIQUEMENT un JSON valide (sans texte autour, sans balises ```json)
sous cette forme exacte :

{
  "students": [
    {"name": "Nom Prénom", "scores": [15.5, 14.0, 16.0]},
    {"name": "Nom Prénom 2", "scores": [12.0, 13.5]}
  ]
}

Si une note est illisible, mets null à sa place. Ne fais aucun commentaire, retourne seulement le JSON.
"""


def _detect_mime_type(image_bytes: bytes) -> str:
    if image_bytes.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if image_bytes[:4] == b"RIFF" and image_bytes[8:12] == b"WEBP":
        return "image/webp"
    return "image/png"


def extract_grades_with_gemini_bytes(image_bytes: bytes, mime_type: Optional[str] = None) -> dict:
    settings = get_settings()
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY non configurée")

    import google.generativeai as genai

    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel(settings.GEMINI_MODEL or "gemini-2.5-flash")

    detected_mime = mime_type or _detect_mime_type(image_bytes)
    response = model.generate_content([
        PROMPT,
        {"mime_type": detected_mime, "data": image_bytes},
    ])

    text = (response.text or "").strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text).strip()
    return json.loads(text)


def extract_grades_with_gemini(image_path: str) -> dict:
    with open(image_path, "rb") as f:
        image_data = f.read()
    return extract_grades_with_gemini_bytes(image_data)