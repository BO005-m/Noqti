import uuid
from typing import Optional
from ..config import get_settings

settings = get_settings()

_PLACEHOLDER_VALUES = {
    "",
    "your-cloud-name",
    "your-api-key",
    "your-api-secret",
    "dummy",
}


def _is_configured() -> bool:
    values = (
        settings.CLOUDINARY_CLOUD_NAME.strip(),
        settings.CLOUDINARY_API_KEY.strip(),
        settings.CLOUDINARY_API_SECRET.strip(),
    )
    return all(v and v not in _PLACEHOLDER_VALUES for v in values)


HAS_CLOUDINARY = False
if _is_configured():
    try:
        import cloudinary
        import cloudinary.uploader
        cloudinary.config(
            cloud_name=settings.CLOUDINARY_CLOUD_NAME,
            api_key=settings.CLOUDINARY_API_KEY,
            api_secret=settings.CLOUDINARY_API_SECRET,
            secure=True
        )
        HAS_CLOUDINARY = True
    except Exception as e:
        print(f"Cloudinary not available (using fallback): {e}")
        HAS_CLOUDINARY = False


def upload_image(file_path: str, folder: str = "noqti") -> Optional[str]:
    if HAS_CLOUDINARY:
        try:
            result = cloudinary.uploader.upload(
                file_path,
                folder=folder
            )
            return result.get("secure_url")
        except Exception as e:
            print(f"Cloudinary upload error (using fallback): {e}")
    return f"https://placehold.co/600x400/lightgray/black?text=Upload+{uuid.uuid4()}"


def upload_image_from_bytes(image_bytes: bytes, folder: str = "noqti") -> Optional[str]:
    if HAS_CLOUDINARY:
        try:
            result = cloudinary.uploader.upload(
                image_bytes,
                folder=folder
            )
            return result.get("secure_url")
        except Exception as e:
            print(f"Cloudinary upload error (using fallback): {e}")
    return f"https://placehold.co/600x400/lightgray/black?text=Upload+{uuid.uuid4()}"
