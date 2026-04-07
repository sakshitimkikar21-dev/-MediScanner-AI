import pdfplumber
import pytesseract
from PIL import Image, ImageOps
import os

# Set Tesseract path for Windows users
tesseract_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
if os.path.exists(tesseract_path):
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

def preprocess_image(img):
    """Convert to grayscale and apply thresholding."""
    img = ImageOps.grayscale(img)
    # Binary threshold
    img = img.point(lambda x: 0 if x < 140 else 255)
    return img

def extract_text(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    try:
        if ext == '.pdf':
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        elif ext in ['.jpg', '.jpeg', '.png']:
            img = Image.open(file_path)
            img = preprocess_image(img)
            text = pytesseract.image_to_string(img)
    except Exception as e:
        print(f"OCR Error: {e}")
        return "Unable to read report clearly"
        
    extracted = text.strip()
    if not extracted or len(extracted) < 10:
        return "Unable to read report clearly"
        
    print(f"--- Extracted Text ---\n{extracted}\n--- End Extracted ---")
    return extracted
