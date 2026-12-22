from PIL import Image
import pytesseract
import cv2
import numpy as np

def preprocess_image(image_path):
    """
    Enhanced image preprocessing for better OCR accuracy.
    """
    # Read image
    image = cv2.imread(image_path)
    
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Apply different preprocessing techniques
    # Method 1: Basic threshold
    _, thresh1 = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Method 2: Adaptive threshold
    thresh2 = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY, 11, 2)
    
    # Method 3: Morphological operations to clean up
    kernel = np.ones((1,1), np.uint8)
    cleaned = cv2.morphologyEx(thresh1, cv2.MORPH_CLOSE, kernel)
    cleaned = cv2.morphologyEx(cleaned, cv2.MORPH_OPEN, kernel)
    
    # Method 4: Gaussian blur + threshold
    blurred = cv2.GaussianBlur(gray, (3, 3), 0)
    _, thresh3 = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Return the cleaned version (usually works best for documents)
    return cleaned

def extract_text(image_path, config='--oem 3 --psm 6'):
    """
    Extract text with configurable OCR settings.
    """
    processed_image = preprocess_image(image_path)
    text = pytesseract.image_to_string(processed_image, config=config)
    return text

def extract_text_multiple_configs(image_path):
    """
    Try multiple OCR configurations and return the best result.
    """
    configs = [
        '--oem 3 --psm 6',  # Default: uniform block of text
        '--oem 3 --psm 4',  # Single column of text of variable sizes
        '--oem 3 --psm 3',  # Fully automatic page segmentation, no OSD
        '--oem 3 --psm 8',  # Single word
        '--oem 3 --psm 7',  # Single text line
        '--oem 1 --psm 6',  # LSTM OCR Engine
    ]
    
    results = []
    processed_image = preprocess_image(image_path)
    
    for config in configs:
        try:
            text = pytesseract.image_to_string(processed_image, config=config)
            # Score based on text length and character variety (simple heuristic)
            score = len(text.strip()) * len(set(text.lower().replace(' ', '')))
            results.append((text, score, config))
        except:
            continue
    
    if results:
        # Return the result with highest score
        best_result = max(results, key=lambda x: x[1])
        return best_result[0], best_result[2]
    
    return "", "--oem 3 --psm 6"

def extract_text_from_image(image):
    text = pytesseract.image_to_string(image)
    return text

def get_text_from_image_file(image_path):
    # Try multiple configurations and return the best result
    best_text, best_config = extract_text_multiple_configs(image_path)
    return best_text.strip()