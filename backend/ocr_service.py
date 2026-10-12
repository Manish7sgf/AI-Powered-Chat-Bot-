"""
OCR Service Module
Enhanced text extraction with post-processing and structure detection
Supports multiple file formats: PDF, Images, Word, Excel, Text, and more
"""
import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import io
import re
import logging
from typing import Tuple, Optional

# Optional imports for additional file formats
try:
    from docx import Document
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

try:
    import pptx
    HAS_PPTX = True
except ImportError:
    HAS_PPTX = False

logger = logging.getLogger(__name__)

# Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = r"D:\Tesseract\tesseract.exe"


class OCRService:
    """
    Handles text extraction from multiple file formats.
    Supports: PDF, Images (PNG/JPG/etc), Word, Excel, PowerPoint, Text files
    Includes post-processing to detect structure and improve quality.
    """
    
    @staticmethod
    def extract_from_file(file_obj) -> Tuple[str, str]:
        """
        Extract text from any supported file format.
        Supports: PDF, Images, Word, Excel, PowerPoint, Text/Code files
        
        Args:
            file_obj: Flask file object
            
        Returns:
            Tuple[str, str]: (extracted_text, file_type) or ("", "") on error
        """
        try:
            filename = file_obj.filename.lower()
            
            # PDF files
            if filename.endswith('.pdf'):
                text = OCRService._extract_pdf(file_obj)
                file_type = "pdf"
            
            # Image files
            elif any(filename.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.gif', '.bmp', '.tiff', '.webp']):
                text = OCRService._extract_image(file_obj)
                file_type = "image"
            
            # Word documents
            elif filename.endswith('.docx') and HAS_DOCX:
                text = OCRService._extract_docx(file_obj)
                file_type = "word"
            
            # Word documents (.doc)
            elif filename.endswith('.doc'):
                text = OCRService._extract_doc(file_obj)
                file_type = "word"
            
            # Excel spreadsheets
            elif filename.endswith(('.xlsx', '.xls')) and HAS_OPENPYXL:
                text = OCRService._extract_excel(file_obj)
                file_type = "excel"
            
            # PowerPoint presentations
            elif filename.endswith('.pptx') and HAS_PPTX:
                text = OCRService._extract_pptx(file_obj)
                file_type = "powerpoint"
            
            # Plain text, code, and data files
            elif any(filename.endswith(ext) for ext in 
                    ['.txt', '.csv', '.json', '.xml', '.html', '.htm', '.md', '.markdown',
                     '.py', '.js', '.java', '.cpp', '.c', '.cs', '.php', '.rb', '.go', '.rs',
                     '.sql', '.sh', '.bash', '.yml', '.yaml', '.toml', '.ini', '.cfg', '.conf',
                     '.css', '.scss', '.sass', '.less', '.jsx', '.tsx', '.ts', '.vue']):
                text = OCRService._extract_text(file_obj)
                file_type = "code" if any(filename.endswith(ext) for ext in 
                    ['.py', '.js', '.java', '.cpp', '.c', '.cs', '.php', '.rb', '.go', '.rs']) else "text"
            
            # Fallback: try to read as plain text
            else:
                logger.info(f"File type not explicitly handled: {filename}, attempting text extraction")
                text = OCRService._extract_text(file_obj)
                file_type = "document"
            
            if not text:
                return "", ""
            
            # Post-process and structure the text
            processed = OCRService.post_process(text)
            
            return processed, file_type
        
        except Exception as e:
            logger.error(f"File extraction error: {e}")
            return "", ""
    
    @staticmethod
    def _extract_pdf(file_obj) -> str:
        """Extract text from PDF using PyMuPDF + OCR."""
        try:
            file_obj.seek(0)
            pdf_bytes = file_obj.read()
            
            if not pdf_bytes:
                return ""
            
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            
            if doc.page_count == 0:
                doc.close()
                return ""
            
            all_text = []
            
            for page_num in range(doc.page_count):
                page = doc[page_num]
                
                # Method 1: Direct text extraction
                page_text = page.get_text().strip()
                
                # Method 2: OCR for image-based PDFs
                try:
                    pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                    img_data = pix.tobytes("png")
                    img = Image.open(io.BytesIO(img_data))
                    ocr_text = pytesseract.image_to_string(img, config='--psm 6').strip()
                    img.close()
                    pix = None
                except Exception as e:
                    logger.debug(f"OCR failed for page {page_num + 1}: {e}")
                    ocr_text = ""
                
                # Merge both (avoid duplication)
                combined = page_text
                if ocr_text and len(ocr_text) > 10:
                    if not any(line.strip() in page_text for line in ocr_text.split('\n')[:3]):
                        combined += "\n" + ocr_text
                
                if combined.strip():
                    all_text.append(f"--- Page {page_num + 1} ---\n{combined}")
            
            doc.close()
            return "\n\n".join(all_text)
        
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            return ""
    
    @staticmethod
    def _extract_image(file_obj) -> str:
        """Extract text from image using Tesseract OCR."""
        try:
            file_obj.seek(0)
            image = Image.open(file_obj)
            
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            # Use standard PSM mode without complex whitelist (Tesseract handles better)
            ocr_text = pytesseract.image_to_string(
                image,
                config='--psm 6'
            ).strip()
            
            image.close()
            return ocr_text
        
        except Exception as e:
            logger.error(f"Image OCR failed: {e}")
            return ""
    
    @staticmethod
    def _extract_text(file_obj) -> str:
        """Extract text from plain text files."""
        try:
            file_obj.seek(0)
            content = file_obj.read().decode('utf-8', errors='ignore')
            return content.strip()
        except Exception as e:
            logger.error(f"Text file extraction failed: {e}")
            return ""
    
    @staticmethod
    def _extract_docx(file_obj) -> str:
        """Extract text from Word (.docx) files."""
        try:
            if not HAS_DOCX:
                logger.warning("python-docx not installed. Install with: pip install python-docx")
                return ""
            
            file_obj.seek(0)
            doc = Document(file_obj)
            
            text_parts = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract from tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells]
                    text_parts.append(" | ".join(row_text))
            
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"Word document extraction failed: {e}")
            return ""

    @staticmethod
    def _extract_doc(file_obj) -> str:
        """
        Extract text from legacy Word 97-2003 (.doc) binary files.
        Uses olefile WordDocument stream parsing + UTF-16LE / ASCII text extraction.
        """
        try:
            file_obj.seek(0)
            data = file_obj.read()
            if not data:
                return ""

            # 1. Try reading as docx in case it's actually a docx with .doc extension
            if HAS_DOCX:
                try:
                    file_obj.seek(0)
                    doc = Document(file_obj)
                    parts = [p.text for p in doc.paragraphs if p.text.strip()]
                    if parts:
                        return "\n\n".join(parts)
                except Exception:
                    pass

            text_chunks = []

            # 2. Extract from OLE WordDocument stream if olefile is available
            try:
                import olefile
                ole = olefile.OleFileIO(io.BytesIO(data))
                if ole.exists('WordDocument'):
                    stream = ole.openstream('WordDocument').read()
                    # Word stores text as Unicode (UTF-16LE) or 8-bit text
                    u_matches = re.findall(b'(?:[\x20-\x7E\t\r\n]\x00){3,}', stream)
                    for m in u_matches:
                        try:
                            s = m.decode('utf-16le', errors='ignore').strip()
                            if len(s) > 2:
                                text_chunks.append(s)
                        except Exception:
                            pass

                    a_matches = re.findall(b'[\x20-\x7E\t\r\n]{4,}', stream)
                    for m in a_matches:
                        try:
                            s = m.decode('latin1', errors='ignore').strip()
                            if len(s) > 2:
                                text_chunks.append(s)
                        except Exception:
                            pass
                ole.close()
            except Exception as e:
                logger.debug(f"OLE extraction fallback: {e}")

            # 3. Raw binary string recovery if chunks are sparse
            if len(text_chunks) < 3:
                u_matches = re.findall(b'(?:[\x20-\x7E\t\r\n]\x00){3,}', data)
                for m in u_matches:
                    try:
                        s = m.decode('utf-16le', errors='ignore').strip()
                        if len(s) > 2 and s not in text_chunks:
                            text_chunks.append(s)
                    except Exception:
                        pass

                a_matches = re.findall(b'[\x20-\x7E\t\r\n]{4,}', data)
                for m in a_matches:
                    try:
                        s = m.decode('latin1', errors='ignore').strip()
                        if len(s) > 2 and s not in text_chunks:
                            text_chunks.append(s)
                    except Exception:
                        pass

            # Filter and deduplicate
            filtered = []
            seen = set()
            for chunk in text_chunks:
                c = chunk.strip()
                if c and c not in seen and len(c) > 1:
                    # Skip common Word internal metadata strings
                    if c in {'Normal', 'Default Paragraph Font', 'Table Grid', 'Times New Roman', 'Arial', 'Calibri'}:
                        continue
                    seen.add(c)
                    filtered.append(c)

            return "\n\n".join(filtered)

        except Exception as e:
            logger.error(f".doc extraction failed: {e}")
            return ""

    @staticmethod
    def _extract_excel(file_obj) -> str:
        """Extract text from Excel (.xlsx, .xls) files."""
        try:
            if not HAS_OPENPYXL:
                logger.warning("openpyxl not installed. Install with: pip install openpyxl")
                return ""
            
            file_obj.seek(0)
            workbook = openpyxl.load_workbook(file_obj, data_only=True)
            
            text_parts = []
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text_parts.append(f"\n=== Sheet: {sheet_name} ===\n")
                
                for row in sheet.iter_rows():
                    row_values = [str(cell.value) if cell.value is not None else "" for cell in row]
                    # Skip empty rows
                    if any(val.strip() for val in row_values):
                        text_parts.append(" | ".join(row_values))
            
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"Excel extraction failed: {e}")
            return ""
    
    @staticmethod
    def _extract_pptx(file_obj) -> str:
        """Extract text from PowerPoint (.pptx) files."""
        try:
            if not HAS_PPTX:
                logger.warning("python-pptx not installed. Install with: pip install python-pptx")
                return ""
            
            file_obj.seek(0)
            presentation = pptx.Presentation(file_obj)
            
            text_parts = []
            for slide_num, slide in enumerate(presentation.slides, 1):
                text_parts.append(f"\n--- Slide {slide_num} ---\n")
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text_parts.append(shape.text)
            
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"PowerPoint extraction failed: {e}")
            return ""
    
    @staticmethod
    def post_process(text: str) -> str:
        """
        Post-process extracted text to improve quality and detect structure.
        
        Args:
            text (str): Raw extracted text
            
        Returns:
            str: Cleaned and structured text
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)  # Max 2 consecutive newlines
        text = re.sub(r'[ \t]+', ' ', text)  # Remove extra spaces/tabs
        
        # Clean OCR artifacts
        text = text.replace('|', 'l')  # Common OCR error
        text = re.sub(r'\.{2,}', '.', text)  # Remove excessive dots
        
        # Structure detection and enhancement
        lines = text.split('\n')
        structured_lines = []
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            if not line:
                continue
            
            # Detect headings (all caps or numbers at line start)
            if (line.isupper() and len(line) > 3) or re.match(r'^\d+\.\s+[A-Z]', line):
                structured_lines.append(f"\n## {line}\n")
            
            # Detect bullet points / lists
            elif re.match(r'^[•\-\*]\s+', line):
                structured_lines.append("- " + re.sub(r'^[•\-\*]\s+', '', line))
            
            # Detect numbered lists
            elif re.match(r'^\d+\.\s+', line):
                structured_lines.append(line)
            
            # Detect table-like patterns (multiple colons or dashes)
            elif '|' in line or re.search(r'-{3,}', line):
                structured_lines.append(line)
            
            else:
                structured_lines.append(line)
        
        result = '\n'.join(structured_lines).strip()
        
        # Final cleanup
        result = re.sub(r'\n{3,}', '\n\n', result)  # Max 2 newlines
        result = re.sub(r'^\s+|\s+$', '', result)  # Trim edges
        
        return result
    
    @staticmethod
    def detect_table_pattern(text: str) -> bool:
        """
        Detect if text appears to contain table data.
        
        Args:
            text (str): Text to analyze
            
        Returns:
            bool: True if table pattern detected
        """
        # Look for table indicators
        has_pipes = '|' in text
        has_dashes = '---' in text or re.search(r'-{5,}', text)
        has_aligned_cols = len(text.split('\n')) > 2 and all(
            len(line.split()) > 2 for line in text.split('\n')[:3] if line.strip()
        )
        
        return has_pipes or (has_dashes and has_aligned_cols)
    
    @staticmethod
    def clean_ai_response(text: str) -> str:
        """
        Clean and format AI-generated responses professionally.
        Preserves code blocks, markdown formatting, and structure.
        
        Args:
            text (str): Raw model response
            
        Returns:
            str: Cleaned and professionally formatted response
        """
        if not text:
            return ""
        
        # Remove special tokens
        tokens_to_remove = [
            '<|eot_id|>', '<|end_of_text|>', '<|im_end|>', '<|im_start|>',
            '<|user|>', '<|assistant|>', '<|system|>', '<|endoftext|>',
            '</s>', '<s>', '[INST]', '[/INST]', '<<SYS>>', '<</SYS>>',
            '<|start_header_id|>', '<|end_header_id|>'
        ]
        
        cleaned = str(text)
        
        for token in tokens_to_remove:
            cleaned = cleaned.replace(token, '')
        
        # Remove special token patterns
        cleaned = re.sub(r'<\|[^|]*\|>', '', cleaned)
        cleaned = re.sub(r'<[^>]*>', '', cleaned)
        cleaned = re.sub(r'\[[^\]]*\]', '', cleaned)
        
        # Preserve code blocks and structure
        lines = cleaned.split('\n')
        cleaned_lines = []
        in_code_block = False
        
        for line in lines:
            # Detect code blocks
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                cleaned_lines.append(line)
            elif in_code_block:
                # Preserve exact formatting in code blocks
                cleaned_lines.append(line)
            else:
                # Clean regular text but preserve structure
                cleaned_line = line.rstrip()
                cleaned_lines.append(cleaned_line)
        
        cleaned = '\n'.join(cleaned_lines)
        
        # Clean up excessive whitespace (but preserve structure)
        cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)
        cleaned = re.sub(r'Assistant:\s*', '', cleaned)
        cleaned = re.sub(r'User:\s*', '', cleaned)
        
        return cleaned.strip()
