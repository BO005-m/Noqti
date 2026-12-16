import base64
import json
import re
import time
from typing import Optional
import requests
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
    api_key = (settings.GEMINI_API_KEY or "").strip()
    if not api_key:
        raise ValueError("GEMINI_API_KEY non configurée")

    model_name = (settings.GEMINI_MODEL or "gemini-3.5-flash-lite").strip()
    if model_name.startswith("models/"):
        model_name = model_name[len("models/"):]

    candidate_models = [model_name]
    for fallback_model in (
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
        "gemini-flash-latest",
        "gemini-flash-lite-latest",
        "gemini-3.8-flash",
        "gemini-3.1-flash-lite",
    ):
        if fallback_model not in candidate_models:
            candidate_models.append(fallback_model)

    detected_mime = mime_type or _detect_mime_type(image_bytes)
    encoded_image = base64.b64encode(image_bytes).decode("ascii")

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": PROMPT},
                    {
                        "inline_data": {
                            "mime_type": detected_mime,
                            "data": encoded_image,
                        }
                    },
                ]
            }
        ],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.1,
        },
    }

    resp = None
    last_error = ""
    transient_statuses = {404, 429, 500, 502, 503, 504}
    for idx, candidate in enumerate(candidate_models):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{candidate}:generateContent"
        try:
            resp = requests.post(
                url,
                headers={
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                },
                json=payload,
                timeout=60,
            )
        except requests.RequestException as req_exc:
            last_error = f"Gemini request error ({candidate}): {req_exc}"
            if idx < len(candidate_models) - 1:
                time.sleep(0.5)
                continue
            raise RuntimeError(last_error) from req_exc

        if resp.ok:
            break
        try:
            detail = resp.json().get("error", {}).get("message", "")
        except Exception:
            detail = resp.text[:300]
        last_error = f"Gemini API HTTP {resp.status_code} ({candidate}): {detail}"
        if resp.status_code not in transient_statuses:
            raise RuntimeError(last_error)
        if resp.status_code in (429, 503) and idx < len(candidate_models) - 1:
            time.sleep(0.5)

    if resp is None or not resp.ok:
        raise RuntimeError(last_error or "Gemini API request failed")

    data = resp.json()
    candidates = data.get("candidates") or []
    if not candidates:
        raise ValueError(f"Gemini n'a retourné aucun résultat: {data}")

    parts = candidates[0].get("content", {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts).strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text).strip()
    return json.loads(text)


def extract_grades_with_gemini(image_path: str) -> dict:
    with open(image_path, "rb") as f:
        image_data = f.read()
    return extract_grades_with_gemini_bytes(image_data)