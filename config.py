"""
Configuration module for PDF OCR Extraction System.

This module contains all configuration settings for OCR processing,
including OCR engine selection, language settings, and processing parameters.
"""

import os
from pathlib import Path

class Config:
    """Configuration class for OCR extraction system."""
    
    # Project directories
    BASE_DIR = Path(__file__).parent
    INPUT_DIR = BASE_DIR / "input"
    OUTPUT_DIR = BASE_DIR / "output"
    
    # OCR Engine Settings
    OCR_ENGINE = "tesseract"  # Options: "tesseract" or "easyocr"
    
    # Tesseract Configuration
    TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"  # Windows default path
    # For Linux/Mac, usually just "tesseract" (in PATH)
    
    # Language Settings
    # Tesseract: 'eng' for English, 'eng+ara' for English + Arabic, etc.
    # EasyOCR: ['en'] for English, ['en', 'ar'] for English + Arabic, etc.
    TESSERACT_LANG = "eng"
    EASYOCR_LANG = ["en"]
    
    # Image Processing Settings
    DPI = 300  # DPI for PDF to image conversion (higher = better quality but slower)
    DPI_FAST = 150  # DPI for fast mode (lower = faster processing)
    GRAYSCALE = True  # Convert images to grayscale for better OCR
    
    # Image Preprocessing
    ENHANCE_CONTRAST = True  # Enhance image contrast
    DENOISE = True  # Apply denoising filter
    SHARPEN = False  # Apply sharpening filter (can help with blurry images)
    
    # Fast Mode Settings
    FAST_MODE = False  # Enable fast mode (lower quality, faster speed)
    FAST_MODE_SKIP_DENOISE = True  # Skip denoising in fast mode
    FAST_MODE_SKIP_ENHANCE = False  # Skip contrast enhancement in fast mode
    
    # OCR Processing Settings
    PRESERVE_INTERWORD_SPACES = True  # Preserve spacing between words
    PSM_MODE = 3  # Tesseract Page Segmentation Mode (3 = Fully automatic page segmentation)
    # PSM Modes:
    # 0 = Orientation and script detection (OSD) only
    # 1 = Automatic page segmentation with OSD
    # 3 = Fully automatic page segmentation, but no OSD (Default)
    # 4 = Assume a single column of text of variable sizes
    # 6 = Assume a single uniform block of text
    # 11 = Sparse text. Find as much text as possible in no particular order
    
    # MCQ Detection Settings
    DETECT_MCQS = True  # Enable MCQ detection
    MCQ_QUESTION_PATTERNS = [
        r'^\s*Q\.?\s*\d+',  # Q1, Q.1, Q 1
        r'^\s*Question\s+\d+',  # Question 1
        r'^\s*\d+\.',  # 1.
        r'^\s*\d+\)',  # 1)
    ]
    MCQ_OPTION_PATTERNS = [
        r'^\s*[A-Ea-e][\).\]:]',  # A) A. A] A:
        r'^\s*\([A-Ea-e]\)',  # (A)
    ]
    
    # Output Settings
    OUTPUT_FORMAT = "txt"  # Output file format
    ADD_METADATA = True  # Add metadata (source file, timestamp) to output
    ADD_PAGE_NUMBERS = True  # Add page numbers to output
    PRESERVE_FORMATTING = True  # Preserve original formatting (headings, spacing)
    
    # Logging Settings
    LOG_LEVEL = "INFO"  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
    LOG_TO_FILE = True
    LOG_FILE = BASE_DIR / "ocr_extraction.log"
    
    # Performance Settings
    MAX_WORKERS = 4  # Number of parallel workers for batch processing
    SHOW_PROGRESS = True  # Show progress bar for multi-page documents
    
    @classmethod
    def create_directories(cls):
        """Create input and output directories if they don't exist."""
        cls.INPUT_DIR.mkdir(exist_ok=True)
        cls.OUTPUT_DIR.mkdir(exist_ok=True)
    
    @classmethod
    def validate_tesseract(cls):
        """Validate Tesseract installation."""
        import shutil
        
        # Check if tesseract is in PATH
        if shutil.which("tesseract"):
            return True
        
        # Check if custom path exists
        if os.path.exists(cls.TESSERACT_CMD):
            return True
        
        return False
    
    @classmethod
    def get_tesseract_config(cls):
        """Get Tesseract configuration string."""
        config = f"--psm {cls.PSM_MODE}"
        if cls.PRESERVE_INTERWORD_SPACES:
            config += " --oem 1"  # Use LSTM OCR Engine Mode
        return config


# Create directories on module import
Config.create_directories()
