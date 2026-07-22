from app.services.ocr_service import process_grade_sheet
from PIL import Image, ImageDraw, ImageFont
import io


def create_test_grade_sheet():
    """Create a simple test grade sheet image"""
    img = Image.new("RGB", (500, 350), color="white")
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except OSError:
        font = ImageFont.load_default()

    draw.text((50, 40), "Nom", fill="black", font=font)
    draw.text((300, 40), "Note", fill="black", font=font)
    draw.text((50, 90), "Ali Benali", fill="black", font=font)
    draw.text((300, 90), "15", fill="black", font=font)
    draw.text((50, 140), "Fatima Alaoui", fill="black", font=font)
    draw.text((300, 140), "17.5", fill="black", font=font)
    draw.text((50, 190), "Omar Idrissi", fill="black", font=font)
    draw.text((300, 190), "12", fill="black", font=font)
    draw.text((50, 240), "Sara Bennani", fill="black", font=font)
    draw.text((300, 240), "19", fill="black", font=font)

    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format="PNG")
    return img_byte_arr.getvalue()


if __name__ == "__main__":
    print("Testing OCR service...")

    test_image = create_test_grade_sheet()
    result = process_grade_sheet(test_image)

    print("\n=== OCR Result ===")
    import json

    print(json.dumps(result, indent=2, ensure_ascii=False))

    if result.get("success") and result.get("rows"):
        print(f"\nExtracted {len(result['rows'])} student rows.")
    else:
        print("\nNo structured rows extracted.")
