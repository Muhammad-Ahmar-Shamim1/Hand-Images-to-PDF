"""
Output Formatter Module for PDF OCR Extraction System.

This module handles formatting and saving extracted text to output files,
preserving structure and adding metadata.
"""

import logging
from pathlib import Path
from typing import List, Optional, Union

from config import Config
from utils import is_heading, format_heading, get_file_metadata, save_text_to_file
from mcq_detector import MCQDetector, MCQ

logger = logging.getLogger(__name__)


class OutputFormatter:
    """Formatter for generating structured output files."""
    
    def __init__(self):
        """Initialize output formatter."""
        self.mcq_detector = MCQDetector()
    
    def format_text(self, text: str, preserve_formatting: bool = None) -> str:
        """
        Format extracted text with enhanced structure.
        
        Args:
            text: Raw extracted text
            preserve_formatting: Whether to preserve formatting (headings, spacing)
                                If None, uses Config.PRESERVE_FORMATTING
            
        Returns:
            Formatted text
        """
        if preserve_formatting is None:
            preserve_formatting = Config.PRESERVE_FORMATTING
        
        if not preserve_formatting:
            return text
        
        lines = text.split('\n')
        formatted_lines = []
        
        for line in lines:
            if not line.strip():
                formatted_lines.append(line)
                continue
            
            # Check if line is a heading
            if is_heading(line):
                formatted_lines.append(format_heading(line))
            else:
                formatted_lines.append(line)
        
        return '\n'.join(formatted_lines)
    
    def process_text_with_mcqs(self, text: str) -> tuple[str, List[MCQ]]:
        """
        Process text to detect and separate MCQs.
        
        Args:
            text: Extracted text
            
        Returns:
            Tuple of (text without MCQs, list of MCQs)
        """
        # Detect MCQs
        mcqs = self.mcq_detector.detect_mcqs(text)
        
        if not mcqs:
            return text, []
        
        # Remove MCQ sections from main text
        text_without_mcqs = self.mcq_detector.remove_mcqs_from_text(text, mcqs)
        
        return text_without_mcqs, mcqs
    
    def format_page_text(self, text: str, page_num: Optional[int] = None) -> str:
        """
        Format text for a single page.
        
        Args:
            text: Page text
            page_num: Optional page number
            
        Returns:
            Formatted page text
        """
        result = ""
        
        # Add page number if enabled
        if Config.ADD_PAGE_NUMBERS and page_num is not None:
            result += f"\n{'=' * 60}\n"
            result += f"PAGE {page_num}\n"
            result += f"{'=' * 60}\n\n"
        
        # Process MCQs if enabled
        if Config.DETECT_MCQS:
            text_without_mcqs, mcqs = self.process_text_with_mcqs(text)
            
            # Format main text
            formatted_text = self.format_text(text_without_mcqs)
            result += formatted_text
            
            # Add MCQs section
            if mcqs:
                mcq_text = self.mcq_detector.format_mcqs(mcqs)
                result += mcq_text
        else:
            # Just format the text
            result += self.format_text(text)
        
        return result
    
    def combine_pages(self, page_texts: List[str]) -> str:
        """
        Combine multiple page texts into single document.
        
        Args:
            page_texts: List of page texts
            
        Returns:
            Combined text
        """
        formatted_pages = []
        
        for i, page_text in enumerate(page_texts, 1):
            formatted_page = self.format_page_text(page_text, page_num=i)
            formatted_pages.append(formatted_page)
        
        return '\n\n'.join(formatted_pages)
    
    def save_single_page(
        self,
        text: str,
        output_path: Union[str, Path],
        source_file: Optional[Union[str, Path]] = None,
        page_num: Optional[int] = None
    ):
        """
        Save single page text to file.
        
        Args:
            text: Page text
            output_path: Output file path
            source_file: Optional source file path for metadata
            page_num: Optional page number
        """
        # Format page text
        formatted_text = self.format_page_text(text, page_num)
        
        # Generate metadata
        metadata = None
        if Config.ADD_METADATA and source_file:
            metadata = get_file_metadata(source_file, page_num)
        
        # Save to file
        save_text_to_file(formatted_text, output_path, metadata)
    
    def save_multi_page(
        self,
        page_texts: List[str],
        output_path: Union[str, Path],
        source_file: Optional[Union[str, Path]] = None
    ):
        """
        Save multi-page document to file.
        
        Args:
            page_texts: List of page texts
            output_path: Output file path
            source_file: Optional source file path for metadata
        """
        # Combine pages
        combined_text = self.combine_pages(page_texts)
        
        # Generate metadata
        metadata = None
        if Config.ADD_METADATA and source_file:
            metadata = get_file_metadata(source_file)
            metadata["Total Pages"] = len(page_texts)
        
        # Save to file
        save_text_to_file(combined_text, output_path, metadata)
    
    def save_extraction_result(
        self,
        text_or_pages: Union[str, List[str]],
        output_path: Union[str, Path],
        source_file: Optional[Union[str, Path]] = None
    ):
        """
        Save extraction result to file (handles both single and multi-page).
        
        Args:
            text_or_pages: Extracted text (string) or list of page texts
            output_path: Output file path
            source_file: Optional source file path for metadata
        """
        if isinstance(text_or_pages, list):
            # Multi-page document
            self.save_multi_page(text_or_pages, output_path, source_file)
        else:
            # Single page/image
            self.save_single_page(text_or_pages, output_path, source_file)
        
        logger.info(f"Saved extraction result to: {output_path}")
