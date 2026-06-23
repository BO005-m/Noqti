from typing import Dict, Any, List
import pytesseract
from PIL import Image
import io


def preprocess_image(image_bytes: bytes) -> Image.Image:
    """
    Clean and preprocess the image for better OCR accuracy
    """
    image = Image.open(io.BytesIO(image_bytes))
    # Convert to grayscale for better OCR
    if image.mode != "L":
        image = image.convert("L")
    return image


def extract_text_with_confidence(image_bytes: bytes) -> List[Dict[str, Any]]:
    """
    Extract text with confidence scores using Tesseract's detailed output
    """
    try:
        # Preprocess image
        image = preprocess_image(image_bytes)
        
        # Get detailed data with confidence scores
        data = pytesseract.image_to_data(
            image,
            lang='ara+fra+eng',
            output_type=pytesseract.Output.DICT
        )
        
        # Organize the results
        results = []
        for i in range(len(data['text'])):
            text = data['text'][i].strip()
            if text:  # Skip empty strings
                results.append({
                    'text': text,
                    'confidence': float(data['conf'][i]),
                    'left': data['left'][i],
                    'top': data['top'][i],
                    'width': data['width'][i],
                    'height': data['height'][i]
                })
        return results
    except Exception as e:
        print(f"OCR extraction error: {e}")
        return []


def validate_grade_data(grade_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate the extracted grade data and add validation status
    """
    is_valid = True
    errors = []
    
    # Validate student name
    if not grade_data.get('student') or len(grade_data['student'].strip()) < 2:
        is_valid = False
        errors.append('Invalid or missing student name')
    
    # Validate grade
    grade = grade_data.get('grade')
    if grade is None:
        is_valid = False
        errors.append('Missing grade')
    elif not isinstance(grade, (int, float)) or grade < 0 or grade > 20:
        is_valid = False
        errors.append('Grade must be between 0 and 20')
    
    # Validate confidence
    confidence = grade_data.get('confidence', 0)
    if confidence < 70:  # Threshold for low confidence
        errors.append('Low confidence score')
    
    return {
        **grade_data,
        'is_valid': is_valid,
        'validation_errors': errors
    }


def parse_grade_sheet(image_bytes: bytes) -> Dict[str, Any]:
    """
    Main OCR pipeline: Preprocess → Extract → Validate → Output
    """
    # Step 1: Get detailed OCR data with confidence
    ocr_results = extract_text_with_confidence(image_bytes)
    
    if not ocr_results:
        return {
            'success': False,
            'message': 'No text extracted from image',
            'data': []
        }
    
    # Step 2: Simple pattern matching for grades (adjust based on your grade sheet format)
    # This example looks for: [Student Name] [Number] or [Number] [Student Name]
    parsed_grades = []
    full_text = ' '.join([item['text'] for item in ocr_results])
    overall_confidence = sum([item['confidence'] for item in ocr_results]) / len(ocr_results) if ocr_results else 0
    
    # Step 3: Validate each parsed grade (for now, just return basic data)
    return {
        'success': True,
        'overall_confidence': round(overall_confidence, 2),
        'total_extracted_items': len(ocr_results),
        'data': ocr_results,
        'raw_text': full_text
    }


# Keep the original functions for backward compatibility
def extract_text_from_image(image_bytes: bytes) -> str:
    try:
        image = preprocess_image(image_bytes)
        text = pytesseract.image_to_string(image, lang='ara+fra+eng')
        return text
    except Exception as e:
        print(f"OCR extraction error: {e}")
        return ""


def parse_grades(text: str) -> List[Dict[str, Any]]:
    # Original simple parsing for backward compatibility
    grades = []
    lines = text.strip().split('\n')
    
    for line in lines[1:]:
        parts = [p.strip() for p in line.split('|') if p.strip()]
        if len(parts) >= 4:
            try:
                grade = {
                    "student_name": parts[0],
                    "subject": parts[1],
                    "score": float(parts[2]),
                    "max_score": float(parts[3])
                }
                grades.append(grade)
            except (ValueError, IndexError):
                continue
    
    return grades


def process_grade_sheet(image_bytes: bytes) -> Dict[str, Any]:
    # Use the new enhanced function
    return parse_grade_sheet(image_bytes)
