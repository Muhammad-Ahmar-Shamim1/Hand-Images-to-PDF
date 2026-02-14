"""
Word Document Export Module for PDF OCR Extraction System.

This module handles conversion of extracted text to Word (.docx) format.
"""

import logging
from pathlib import Path
from typing import Optional, Union
from datetime import datetime

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


def create_word_document(
    text: str,
    output_path: Union[str, Path],
    source_filename: Optional[str] = None,
    title: Optional[str] = None
) -> Path:
    """
    Convert extracted text to a Word document.
    
    Args:
        text: Extracted text content
        output_path: Path where Word document will be saved
        source_filename: Optional name of source PDF file
        title: Optional title for the document
        
    Returns:
        Path to created Word document
    """
    try:
        output_path = Path(output_path)
        
        # Create document
        doc = Document()
        
        # Add title
        if title:
            title_para = doc.add_paragraph(title)
            title_para.style = 'Heading 1'
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Add source info if provided
            if source_filename:
                info_para = doc.add_paragraph()
                info_para.add_run("Source: ").bold = True
                info_para.add_run(source_filename)
                info_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # Add timestamp
                timestamp_para = doc.add_paragraph()
                timestamp_para.add_run("Extracted: ").bold = True
                timestamp_para.add_run(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                timestamp_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            
            # Add separator
            doc.add_paragraph("_" * 80)
        
        # Process text content
        lines = text.split('\n')
        
        for line in lines:
            if not line.strip():
                # Add empty paragraph for spacing
                doc.add_paragraph()
            elif line.startswith('=' * 10):
                # Skip separator lines
                continue
            elif line.startswith('PAGE'):
                # Format page headers
                para = doc.add_paragraph()
                para.add_run(line).bold = True
                para.runs[0].font.size = Pt(12)
                para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif line.startswith('Q.') or line.startswith('Question'):
                # Format MCQ questions
                para = doc.add_paragraph(line, style='List Number')
                para.runs[0].bold = True
            elif line[0] in 'ABCDE' and len(line) > 1 and line[1] in ').:':
                # Format MCQ options
                para = doc.add_paragraph(line, style='List Bullet')
            else:
                # Regular text
                para = doc.add_paragraph(line)
                para.paragraph_format.space_after = Pt(6)
        
        # Save document
        doc.save(output_path)
        logger.info(f"Word document created successfully: {output_path}")
        return output_path
        
    except Exception as e:
        logger.error(f"Error creating Word document: {e}")
        raise


def text_to_docx(text: str, output_path: Union[str, Path]) -> Path:
    """
    Simplified function to convert text to DOCX format.
    
    Args:
        text: Extracted text content
        output_path: Path where Word document will be saved
        
    Returns:
        Path to created Word document
    """
    return create_word_document(text, output_path)


def create_word_document_from_file(
    text_file_path: Union[str, Path],
    output_path: Union[str, Path]
) -> Path:
    """
    Create Word document from an existing text file.
    
    Args:
        text_file_path: Path to input text file
        output_path: Path where Word document will be saved
        
    Returns:
        Path to created Word document
    """
    text_file_path = Path(text_file_path)
    
    if not text_file_path.exists():
        raise FileNotFoundError(f"Text file not found: {text_file_path}")
    
    # Read text file
    with open(text_file_path, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Create Word document
    return create_word_document(
        text,
        output_path,
        source_filename=text_file_path.name,
        title=f"Extracted Text: {text_file_path.stem}"
    )
