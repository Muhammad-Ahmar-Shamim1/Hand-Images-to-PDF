"""
Utility functions for PDF OCR Extraction System.

This module provides helper functions for image preprocessing,
text cleaning, file operations, and logging.
"""

import logging
import re
from pathlib import Path
from datetime import datetime
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import cv2

from config import Config


def setup_logging():
    """Configure logging for the application."""
    log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, Config.LOG_LEVEL),
        format=log_format
    )
    
    # Add file handler if enabled
    if Config.LOG_TO_FILE:
        file_handler = logging.FileHandler(Config.LOG_FILE)
        file_handler.setFormatter(logging.Formatter(log_format))
        logging.getLogger().addHandler(file_handler)
    
    return logging.getLogger(__name__)


logger = setup_logging()


def preprocess_image(image):
    """
    Preprocess image for better OCR accuracy.
    
    Args:
        image: PIL Image object
        
    Returns:
        PIL Image: Preprocessed image
    """
    logger.debug("Preprocessing image for OCR")
    
    # Convert to grayscale if enabled
    if Config.GRAYSCALE and image.mode != 'L':
        image = image.convert('L')
        logger.debug("Converted image to grayscale")
    
    # Enhance contrast
    if Config.ENHANCE_CONTRAST:
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2.0)  # Increase contrast
        logger.debug("Enhanced image contrast")
    
    # Apply denoising
    if Config.DENOISE:
        # Convert PIL to OpenCV format
        img_array = np.array(image)
        
        # Apply denoising
        if len(img_array.shape) == 2:  # Grayscale
            denoised = cv2.fastNlMeansDenoising(img_array, None, 10, 7, 21)
        else:  # Color
            denoised = cv2.fastNlMeansDenoisingColored(img_array, None, 10, 10, 7, 21)
        
        # Convert back to PIL
        image = Image.fromarray(denoised)
        logger.debug("Applied denoising filter")
    
    # Apply sharpening
    if Config.SHARPEN:
        image = image.filter(ImageFilter.SHARPEN)
        logger.debug("Applied sharpening filter")
    
    return image


def clean_text(text):
    """
    Clean and normalize extracted text.
    
    Args:
        text: Raw OCR text
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace while preserving intentional spacing
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # Remove leading/trailing whitespace
        line = line.strip()
        
        # Replace multiple spaces with single space (but preserve indentation)
        if line:
            # Count leading spaces for indentation
            leading_spaces = len(line) - len(line.lstrip())
            content = ' '.join(line.split())
            line = ' ' * leading_spaces + content
        
        cleaned_lines.append(line)
    
    # Join lines and remove excessive blank lines (max 2 consecutive)
    text = '\n'.join(cleaned_lines)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text


def is_heading(line):
    """
    Detect if a line is likely a heading.
    
    Args:
        line: Text line to check
        
    Returns:
        bool: True if line appears to be a heading
    """
    if not line or len(line.strip()) == 0:
        return False
    
    line = line.strip()
    
    # Heuristics for heading detection:
    # 1. Short lines (< 60 chars)
    # 2. All caps
    # 3. Ends without punctuation (except :)
    # 4. Contains numbers followed by period (e.g., "1. Introduction")
    
    if len(line) > 60:
        return False
    
    # Check if all caps (excluding numbers and special chars)
    letters = [c for c in line if c.isalpha()]
    if letters and all(c.isupper() for c in letters):
        return True
    
    # Check for numbered headings (1. Introduction, Chapter 1, etc.)
    if re.match(r'^\d+\.?\s+[A-Z]', line):
        return True
    
    # Check if ends with colon (common for headings)
    if line.endswith(':'):
        return True
    
    return False


def format_heading(line):
    """
    Format a line as a heading with visual separation.
    
    Args:
        line: Heading text
        
    Returns:
        str: Formatted heading
    """
    return f"\n{'=' * 60}\n{line.upper()}\n{'=' * 60}\n"


def get_output_filename(input_path, page_num=None):
    """
    Generate output filename based on input file.
    
    Args:
        input_path: Path to input file
        page_num: Optional page number for multi-page documents
        
    Returns:
        Path: Output file path
    """
    input_path = Path(input_path)
    base_name = input_path.stem
    
    if page_num is not None:
        output_name = f"{base_name}_page_{page_num}.txt"
    else:
        output_name = f"{base_name}_extracted.txt"
    
    return Config.OUTPUT_DIR / output_name


def save_text_to_file(text, output_path, metadata=None):
    """
    Save extracted text to file with optional metadata.
    
    Args:
        text: Extracted text content
        output_path: Path to output file
        metadata: Optional dictionary of metadata to include
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        # Write metadata if enabled
        if Config.ADD_METADATA and metadata:
            f.write("=" * 60 + "\n")
            f.write("DOCUMENT METADATA\n")
            f.write("=" * 60 + "\n")
            for key, value in metadata.items():
                f.write(f"{key}: {value}\n")
            f.write("=" * 60 + "\n\n")
        
        # Write main content
        f.write(text)
    
    logger.info(f"Saved extracted text to: {output_path}")


def get_file_metadata(file_path, page_num=None):
    """
    Generate metadata dictionary for a file.
    
    Args:
        file_path: Path to source file
        page_num: Optional page number
        
    Returns:
        dict: Metadata dictionary
    """
    metadata = {
        "Source File": Path(file_path).name,
        "Extraction Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "OCR Engine": Config.OCR_ENGINE.upper(),
    }
    
    if page_num is not None:
        metadata["Page Number"] = page_num
    
    return metadata


def is_valid_image_file(file_path):
    """
    Check if file is a valid image file.
    
    Args:
        file_path: Path to file
        
    Returns:
        bool: True if valid image file
    """
    valid_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    return Path(file_path).suffix.lower() in valid_extensions


def is_valid_pdf_file(file_path):
    """
    Check if file is a valid PDF file.
    
    Args:
        file_path: Path to file
        
    Returns:
        bool: True if valid PDF file
    """
    return Path(file_path).suffix.lower() == '.pdf'


def get_all_input_files():
    """
    Get all valid input files from input directory.
    
    Returns:
        list: List of Path objects for valid input files
    """
    input_files = []
    
    for file_path in Config.INPUT_DIR.iterdir():
        if file_path.is_file():
            if is_valid_pdf_file(file_path) or is_valid_image_file(file_path):
                input_files.append(file_path)
    
    return sorted(input_files)


def create_progress_bar(total, desc="Processing"):
    """
    Create a progress bar for tracking operations.
    
    Args:
        total: Total number of items
        desc: Description for progress bar
        
    Returns:
        tqdm progress bar or None if progress disabled
    """
    if not Config.SHOW_PROGRESS:
        return None
    
    try:
        from tqdm import tqdm
        return tqdm(total=total, desc=desc, unit="page")
    except ImportError:
        logger.warning("tqdm not installed. Progress bar disabled.")
        return None
