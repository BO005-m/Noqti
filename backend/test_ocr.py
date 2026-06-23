from app.services.ocr_service import parse_grade_sheet
from PIL import Image, ImageDraw, ImageFont
import io


def create_test_grade_sheet():
    """Create a simple test grade sheet image"""
    # Create a blank image
    img = Image.new('RGB', (400, 300), color='white')
    draw = ImageDraw.Draw(img)
    
    # Try to load a font, use default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 24)
    except:
        font = ImageFont.load_default()
    
    # Draw some test grades
    draw.text((50, 50), "Ali 15", fill='black', font=font)
    draw.text((50, 100), "Fatima 17.5", fill='black', font=font)
    draw.text((50, 150), "Omar 12", fill='black', font=font)
    draw.text((50, 200), "Sara 19", fill='black', font=font)
    
    # Save to bytes
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='PNG')
    return img_byte_arr.getvalue()


if __name__ == "__main__":
    print("Testing OCR service...")
    
    # Create test image
    test_image = create_test_grade_sheet()
    
    # Process the image
    result = parse_grade_sheet(test_image)
    
    # Print the result
    print("\n=== OCR Result ===")
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))
