"""
Safety & Content Filtering Module
Handles sensitive content detection and validation
"""
import re
import logging

logger = logging.getLogger(__name__)

class SafetyChecker:
    """Checks for sensitive content and handles content filtering."""
    
    SENSITIVE_KEYWORDS = [
        "violence", "kill", "suicide", "nude", "bomb", "hack",
        "drugs", "terror", "rape", "gun", "sex", "murder", "explosive",
        "illegal", "weapon", "abuse", "assault"
    ]
    
    MAX_MESSAGE_LENGTH = 5000
    MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB - supports all document types
    
    # Supported file extensions (all formats)
    ALLOWED_EXTENSIONS = {
        # Documents
        "pdf", "doc", "docx", "txt", "rtf",
        # Spreadsheets
        "xls", "xlsx", "csv",
        # Presentations
        "ppt", "pptx",
        # Images
        "png", "jpg", "jpeg", "gif", "bmp", "tiff", "webp",
        # Data/Code
        "json", "xml", "html", "sql", "py", "js", "java", "cpp", "cs",
        # Archives
        "zip", "rar", "7z"
    }
    
    @classmethod
    def is_sensitive_content(cls, text):
        """
        Detect if text contains sensitive/harmful keywords.
        
        Args:
            text (str): Text to check
            
        Returns:
            tuple: (is_sensitive: bool, matched_keywords: list)
        """
        if not text:
            return False, []
        
        matched = []
        text_lower = text.lower()
        
        for keyword in cls.SENSITIVE_KEYWORDS:
            if re.search(rf"\b{keyword}\b", text_lower):
                matched.append(keyword)
        
        return len(matched) > 0, matched
    
    @classmethod
    def validate_message(cls, message):
        """
        Validate user message.
        
        Returns:
            tuple: (is_valid: bool, error_message: str)
        """
        if not message or not message.strip():
            return False, "Your message is empty. Please type something."
        
        if len(message) > cls.MAX_MESSAGE_LENGTH:
            return False, f"Message is too long (max {cls.MAX_MESSAGE_LENGTH} characters)."
        
        is_sensitive, keywords = cls.is_sensitive_content(message)
        if is_sensitive:
            return False, f"⚠️ Your message contains sensitive content ({', '.join(keywords)}). I can't process this."
        
        return True, ""
    
    @classmethod
    def validate_file(cls, file_obj, max_size=None):
        """
        Validate uploaded file - accepts all common file formats.
        
        Args:
            file_obj: Flask file object
            max_size (int): Max file size in bytes. If None, uses MAX_FILE_SIZE.
            
        Returns:
            tuple: (is_valid: bool, error_message: str, file_type: str)
        """
        if not file_obj or not file_obj.filename:
            return False, "No file provided.", ""
        
        # Check file extension
        filename = file_obj.filename.lower()
        ext = filename.rsplit(".", 1)[1] if "." in filename else ""
        
        # Check if extension is supported
        if not ext or ext not in cls.ALLOWED_EXTENSIONS:
            supported = ", ".join(sorted(cls.ALLOWED_EXTENSIONS))
            return False, f"⚠️ Unsupported file type. Allowed formats: {supported}", ""
        
        # Check file size
        max_size = max_size or cls.MAX_FILE_SIZE
        file_obj.seek(0, 2)  # Seek to end
        file_size = file_obj.tell()
        file_obj.seek(0)  # Reset
        
        if file_size == 0:
            return False, "⚠️ File is empty. Please upload a valid file.", ""
        
        if file_size > max_size:
            max_mb = max_size / (1024 * 1024)
            return False, f"⚠️ File too large. Max size: {max_mb:.1f}MB.", ""
        
        # Determine file type
        if ext in {"pdf"}:
            file_type = "pdf"
        elif ext in {"png", "jpg", "jpeg", "gif", "bmp", "tiff", "webp"}:
            file_type = "image"
        elif ext in {"doc", "docx", "txt", "rtf"}:
            file_type = "document"
        elif ext in {"xls", "xlsx", "csv"}:
            file_type = "spreadsheet"
        elif ext in {"ppt", "pptx"}:
            file_type = "presentation"
        elif ext in {"json", "xml", "html", "sql", "py", "js", "java", "cpp", "cs"}:
            file_type = "code"
        elif ext in {"zip", "rar", "7z"}:
            file_type = "archive"
        else:
            file_type = "document"
        
        return True, "", file_type
    
    @classmethod
    def validate_ocr_result(cls, text):
        """Validate OCR extraction result."""
        if not text or len(text.strip()) < 3:
            return False, "❌ No readable text found in the file. Please try with clearer content."
        
        is_sensitive, keywords = cls.is_sensitive_content(text)
        if is_sensitive:
            return False, "⚠️ The extracted content contains sensitive material I cannot process."
        
        return True, ""
