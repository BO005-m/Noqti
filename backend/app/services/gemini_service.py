import google.generativeai as genai
import json
from app.config import get_settings

settings = get_settings()
genai.configure(api_key=settings.GEMINI_API_KEY)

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


def extract_grades_with_gemini(image_path: str) -> dict:
    if not settings.GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY non configurée")

    model = genai.GenerativeModel("gemini-flash-latest")

    with open(image_path, "rb") as f:
        image_data = f.read()

    response = model.generate_content([
        PROMPT,
        {"mime_type": "image/png", "data": image_data}
    ])

    text = response.text.strip()
    # nettoyage au cas où Gemini renvoie quand même des balises markdown
    text = text.replace("```json", "").replace("```", "").strip()

    return json.loads(text)