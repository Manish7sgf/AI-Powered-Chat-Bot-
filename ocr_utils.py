import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import io
import os
import logging

# Path to Tesseract executable
pytesseract.pytesseract.tesseract_cmd = r"D:\Tesseract\tesseract.exe"

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def extract_text_from_file(file):
    """
    Extract text from PDF or image file using PyMuPDF + Tesseract OCR.
    Works for Flask (file.mimetype) and local files.
    """
    
    try:
        # Detect file type (works for Flask + local files)
        if hasattr(file, "mimetype"):
            file_type = file.mimetype.lower()
        else:
            file_type = os.path.splitext(file.name)[1].lower()

        text = ""

        # ---------- PDF ----------
        if file_type == "application/pdf" or file_type.endswith(".pdf"):
            try:
                file.seek(0)  # Reset file pointer
                pdf_bytes = file.read()
                
                if not pdf_bytes:
                    return "❌ PDF file is empty or corrupted."
                
                doc = fitz.open(stream=pdf_bytes, filetype="pdf")
                
                if doc.page_count == 0:
                    doc.close()
                    return "❌ PDF contains no pages."

                for page_num in range(doc.page_count):
                    page = doc[page_num]
                    
                    # Get normal PDF text
                    page_text = page.get_text().strip()

                    # OCR page image to catch image text
                    try:
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # Higher resolution for better OCR
                        img_data = pix.tobytes("png")
                        img = Image.open(io.BytesIO(img_data))
                        ocr_text = pytesseract.image_to_string(img, config='--psm 6').strip()
                        
                        # Clean up image
                        img.close()
                        pix = None
                        
                    except Exception as ocr_error:
                        logger.warning(f"OCR failed for page {page_num + 1}: {ocr_error}")
                        ocr_text = ""

                    # Merge both (avoid duplicate text)
                    combined = page_text
                    if ocr_text and len(ocr_text) > 3:  # Only add meaningful OCR text
                        # Check if OCR text is significantly different
                        if not any(line.strip() in page_text for line in ocr_text.split('\n') if line.strip()):
                            combined += "\n" + ocr_text

                    if combined.strip():
                        text += combined + "\n\n"

                doc.close()
                
                if not text.strip():
                    return "❌ No text could be extracted from the PDF."
                
                return text.strip()
                
            except Exception as pdf_error:
                logger.error(f"PDF processing error: {pdf_error}")
                return f"❌ Error processing PDF: {str(pdf_error)}"

        # ---------- Image ----------
        elif file_type in ["image/png", "image/jpeg", "image/jpg", "image/gif", "image/bmp"] or \
             file_type.endswith((".png", ".jpg", ".jpeg", ".gif", ".bmp")):
            try:
                file.seek(0)  # Reset file pointer
                image = Image.open(file)
                
                # Convert to RGB if necessary
                if image.mode in ('RGBA', 'LA', 'P'):
                    image = image.convert('RGB')
                
                # Use OCR with better configuration
                ocr_text = pytesseract.image_to_string(
                    image, 
                    config='--psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?:;()[]{}"\'-/\\ \n'
                ).strip()
                
                image.close()
                
                if not ocr_text or len(ocr_text) < 3:
                    return "❌ No readable text found in the image."
                
                return ocr_text
                
            except Exception as img_error:
                logger.error(f"Image processing error: {img_error}")
                return f"❌ Error processing image: {str(img_error)}"

        # ---------- Unsupported ----------
        else:
            supported_formats = "PDF, PNG, JPEG, JPG, GIF, BMP"
            return f"❌ Unsupported file type. Supported formats: {supported_formats}"
            
    except Exception as e:
        logger.error(f"General file processing error: {e}")
        return f"❌ Error processing file: {str(e)}"

def test_tesseract_installation():
    """Test if Tesseract is properly installed and accessible."""
    try:
        version = pytesseract.get_tesseract_version()
        logger.info(f"Tesseract version: {version}")
        return True
    except Exception as e:
        logger.error(f"Tesseract not accessible: {e}")
        return False

# Test Tesseract installation when module is imported
if __name__ == "__main__":
    if test_tesseract_installation():
        print("✅ Tesseract is properly configured")
    else:
        print("❌ Tesseract configuration issue")
