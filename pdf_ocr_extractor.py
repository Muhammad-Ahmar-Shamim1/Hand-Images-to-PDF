"""
Main PDF OCR Extraction Engine.

This module provides the core OCR functionality for extracting text from
PDF files and images using Tesseract or EasyOCR.
"""

import logging
from pathlib import Path
from typing import List, Optional, Union
from PIL import Image
import pytesseract

from config import Config
from utils import preprocess_image, clean_text

logger = logging.getLogger(__name__)


class OCREngine:
    """OCR Engine for text extraction from images."""
    
    def __init__(self, engine: str = None):
        """
        Initialize OCR engine.
        
        Args:
            engine: OCR engine to use ('tesseract' or 'easyocr')
                   If None, uses Config.OCR_ENGINE
        """
        self.engine = engine or Config.OCR_ENGINE
        self.easyocr_reader = None
        
        # Configure Tesseract if using it
        if self.engine == "tesseract":
            self._configure_tesseract()
        elif self.engine == "easyocr":
            self._initialize_easyocr()
        else:
            raise ValueError(f"Unsupported OCR engine: {self.engine}")
        
        logger.info(f"Initialized OCR engine: {self.engine}")
    
    def _configure_tesseract(self):
        """Configure Tesseract OCR."""
        # Set Tesseract command path
        if hasattr(pytesseract, 'pytesseract'):
            pytesseract.pytesseract.tesseract_cmd = Config.TESSERACT_CMD
        
        # Validate Tesseract installation
        if not Config.validate_tesseract():
            logger.warning(
                "Tesseract not found in PATH or at configured location. "
                "Please install Tesseract OCR or update Config.TESSERACT_CMD"
            )
    
    def _initialize_easyocr(self):
        """Initialize EasyOCR reader."""
        try:
            import easyocr
            self.easyocr_reader = easyocr.Reader(Config.EASYOCR_LANG, gpu=False)
            logger.info(f"Initialized EasyOCR with languages: {Config.EASYOCR_LANG}")
        except ImportError:
            logger.error("EasyOCR not installed. Install with: pip install easyocr")
            raise
    
    def extract_text_from_image(self, image: Union[Image.Image, str, Path]) -> str:
        """
        Extract text from a single image.
        
        Args:
            image: PIL Image object or path to image file
            
        Returns:
            Extracted text
        """
        # Load image if path provided
        if isinstance(image, (str, Path)):
            image = Image.open(image)
        
        # Preprocess image
        processed_image = preprocess_image(image)
        
        # Extract text based on engine
        if self.engine == "tesseract":
            text = self._extract_with_tesseract(processed_image)
        else:  # easyocr
            text = self._extract_with_easyocr(processed_image)
        
        # Clean extracted text
        text = clean_text(text)
        
        return text
    
    def _extract_with_tesseract(self, image: Image.Image) -> str:
        """
        Extract text using Tesseract OCR.
        
        Args:
            image: PIL Image object
            
        Returns:
            Extracted text
        """
        try:
            config = Config.get_tesseract_config()
            text = pytesseract.image_to_string(
                image,
                lang=Config.TESSERACT_LANG,
                config=config
            )
            logger.debug(f"Extracted {len(text)} characters with Tesseract")
            return text
        except Exception as e:
            logger.error(f"Tesseract extraction failed: {e}")
            raise
    
    def _extract_with_easyocr(self, image: Image.Image) -> str:
        """
        Extract text using EasyOCR.
        
        Args:
            image: PIL Image object
            
        Returns:
            Extracted text
        """
        try:
            import numpy as np
            
            # Convert PIL Image to numpy array
            img_array = np.array(image)
            
            # Perform OCR
            results = self.easyocr_reader.readtext(img_array)
            
            # Combine text results
            # EasyOCR returns list of (bbox, text, confidence)
            text_lines = [result[1] for result in results]
            text = '\n'.join(text_lines)
            
            logger.debug(f"Extracted {len(text)} characters with EasyOCR")
            return text
        except Exception as e:
            logger.error(f"EasyOCR extraction failed: {e}")
            raise
    
    def extract_text_from_images(self, images: List[Union[Image.Image, str, Path]]) -> List[str]:
        """
        Extract text from multiple images.
        
        Args:
            images: List of PIL Image objects or paths to image files
            
        Returns:
            List of extracted text strings
        """
        texts = []
        total = len(images)
        
        logger.info(f"Extracting text from {total} images")
        
        for i, image in enumerate(images, 1):
            logger.debug(f"Processing image {i}/{total}")
            text = self.extract_text_from_image(image)
            texts.append(text)
        
        return texts


class PDFConverter:
    """Converter for PDF files to images."""
    
    @staticmethod
    def pdf_to_images(pdf_path: Union[str, Path]) -> List[Image.Image]:
        """
        Convert PDF file to list of images (one per page).
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of PIL Image objects
        """
        try:
            from pdf2image import convert_from_path
            
            pdf_path = Path(pdf_path)
            logger.info(f"Converting PDF to images: {pdf_path.name}")
            
            # Convert PDF to images
            images = convert_from_path(
                pdf_path,
                dpi=Config.DPI,
                grayscale=Config.GRAYSCALE
            )
            
            logger.info(f"Converted PDF to {len(images)} images")
            return images
            
        except ImportError:
            logger.error(
                "pdf2image not installed or poppler not found. "
                "Install with: pip install pdf2image\n"
                "Also install poppler: https://github.com/oschwartz10612/poppler-windows/releases/"
            )
            raise
        except Exception as e:
            logger.error(f"PDF conversion failed: {e}")
            raise
    
    @staticmethod
    def get_page_count(pdf_path: Union[str, Path]) -> int:
        """
        Get number of pages in PDF.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Number of pages
        """
        try:
            from pdf2image import pdfinfo_from_path
            
            info = pdfinfo_from_path(pdf_path)
            return info.get('Pages', 0)
        except Exception as e:
            logger.warning(f"Could not get page count: {e}")
            return 0


class PDFOCRExtractor:
    """Main class for extracting text from PDFs using OCR."""
    
    def __init__(self, engine: str = None):
        """
        Initialize PDF OCR Extractor.
        
        Args:
            engine: OCR engine to use ('tesseract' or 'easyocr')
        """
        self.ocr_engine = OCREngine(engine)
        self.pdf_converter = PDFConverter()
    
    def extract_from_pdf(self, pdf_path: Union[str, Path]) -> List[str]:
        """
        Extract text from PDF file.
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of extracted text strings (one per page)
        """
        pdf_path = Path(pdf_path)
        logger.info(f"Starting OCR extraction from PDF: {pdf_path.name}")
        
        # Convert PDF to images
        images = self.pdf_converter.pdf_to_images(pdf_path)
        
        # Extract text from images
        texts = self.ocr_engine.extract_text_from_images(images)
        
        logger.info(f"Completed OCR extraction from {len(texts)} pages")
        return texts
    
    def extract_from_image(self, image_path: Union[str, Path]) -> str:
        """
        Extract text from image file.
        
        Args:
            image_path: Path to image file
            
        Returns:
            Extracted text
        """
        image_path = Path(image_path)
        logger.info(f"Starting OCR extraction from image: {image_path.name}")
        
        text = self.ocr_engine.extract_text_from_image(image_path)
        
        logger.info("Completed OCR extraction from image")
        return text
    
    def extract_from_file(self, file_path: Union[str, Path]) -> Union[str, List[str]]:
        """
        Extract text from file (PDF or image).
        
        Args:
            file_path: Path to file
            
        Returns:
            Extracted text (string for images, list of strings for PDFs)
        """
        file_path = Path(file_path)
        
        if file_path.suffix.lower() == '.pdf':
            return self.extract_from_pdf(file_path)
        else:
            return self.extract_from_image(file_path)
