"""
Main Processing Module for PDF OCR Extraction System.

This module orchestrates the entire extraction pipeline, handling
batch processing and coordinating between OCR, MCQ detection, and output formatting.
"""

import logging
from pathlib import Path
from typing import List, Union, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import Config
from pdf_ocr_extractor import PDFOCRExtractor
from output_formatter import OutputFormatter
from utils import (
    get_output_filename,
    is_valid_pdf_file,
    is_valid_image_file,
    get_all_input_files,
    create_progress_bar
)

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Main processor for handling document OCR extraction."""
    
    def __init__(self, engine: str = None):
        """
        Initialize document processor.
        
        Args:
            engine: OCR engine to use ('tesseract' or 'easyocr')
        """
        self.extractor = PDFOCRExtractor(engine)
        self.formatter = OutputFormatter()
    
    def process_file(
        self,
        input_path: Union[str, Path],
        output_path: Optional[Union[str, Path]] = None
    ) -> Path:
        """
        Process a single file (PDF or image).
        
        Args:
            input_path: Path to input file
            output_path: Optional output path (auto-generated if not provided)
            
        Returns:
            Path to output file
        """
        input_path = Path(input_path)
        
        # Validate input file
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        if not (is_valid_pdf_file(input_path) or is_valid_image_file(input_path)):
            raise ValueError(f"Unsupported file type: {input_path.suffix}")
        
        logger.info(f"Processing file: {input_path.name}")
        
        # Extract text
        extracted_text = self.extractor.extract_from_file(input_path)
        
        # Generate output path if not provided
        if output_path is None:
            output_path = get_output_filename(input_path)
        
        # Save formatted output
        self.formatter.save_extraction_result(
            extracted_text,
            output_path,
            source_file=input_path
        )
        
        logger.info(f"Successfully processed: {input_path.name}")
        return Path(output_path)
    
    def process_directory(
        self,
        input_dir: Union[str, Path] = None,
        output_dir: Union[str, Path] = None
    ) -> List[Path]:
        """
        Process all valid files in a directory.
        
        Args:
            input_dir: Input directory (uses Config.INPUT_DIR if not provided)
            output_dir: Output directory (uses Config.OUTPUT_DIR if not provided)
            
        Returns:
            List of output file paths
        """
        # Use default directories if not provided
        if input_dir is None:
            input_dir = Config.INPUT_DIR
        if output_dir is None:
            output_dir = Config.OUTPUT_DIR
        
        input_dir = Path(input_dir)
        output_dir = Path(output_dir)
        
        # Get all valid input files
        input_files = []
        for file_path in input_dir.iterdir():
            if file_path.is_file():
                if is_valid_pdf_file(file_path) or is_valid_image_file(file_path):
                    input_files.append(file_path)
        
        if not input_files:
            logger.warning(f"No valid files found in: {input_dir}")
            return []
        
        logger.info(f"Found {len(input_files)} files to process")
        
        # Process files
        output_files = []
        for input_file in input_files:
            try:
                output_path = output_dir / f"{input_file.stem}_extracted.txt"
                result = self.process_file(input_file, output_path)
                output_files.append(result)
            except Exception as e:
                logger.error(f"Failed to process {input_file.name}: {e}")
        
        logger.info(f"Successfully processed {len(output_files)}/{len(input_files)} files")
        return output_files
    
    def process_batch(
        self,
        input_files: List[Union[str, Path]],
        output_dir: Union[str, Path] = None,
        parallel: bool = False
    ) -> List[Path]:
        """
        Process multiple files in batch.
        
        Args:
            input_files: List of input file paths
            output_dir: Output directory (uses Config.OUTPUT_DIR if not provided)
            parallel: Whether to process files in parallel
            
        Returns:
            List of output file paths
        """
        if output_dir is None:
            output_dir = Config.OUTPUT_DIR
        
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Processing batch of {len(input_files)} files")
        
        if parallel and len(input_files) > 1:
            return self._process_batch_parallel(input_files, output_dir)
        else:
            return self._process_batch_sequential(input_files, output_dir)
    
    def _process_batch_sequential(
        self,
        input_files: List[Union[str, Path]],
        output_dir: Path
    ) -> List[Path]:
        """Process files sequentially."""
        output_files = []
        progress_bar = create_progress_bar(len(input_files), desc="Processing files")
        
        for input_file in input_files:
            try:
                input_path = Path(input_file)
                output_path = output_dir / f"{input_path.stem}_extracted.txt"
                result = self.process_file(input_path, output_path)
                output_files.append(result)
            except Exception as e:
                logger.error(f"Failed to process {input_file}: {e}")
            finally:
                if progress_bar:
                    progress_bar.update(1)
        
        if progress_bar:
            progress_bar.close()
        
        return output_files
    
    def _process_batch_parallel(
        self,
        input_files: List[Union[str, Path]],
        output_dir: Path
    ) -> List[Path]:
        """Process files in parallel."""
        output_files = []
        
        with ThreadPoolExecutor(max_workers=Config.MAX_WORKERS) as executor:
            # Submit all tasks
            future_to_file = {}
            for input_file in input_files:
                input_path = Path(input_file)
                output_path = output_dir / f"{input_path.stem}_extracted.txt"
                future = executor.submit(self.process_file, input_path, output_path)
                future_to_file[future] = input_path
            
            # Collect results with progress tracking
            progress_bar = create_progress_bar(len(input_files), desc="Processing files")
            
            for future in as_completed(future_to_file):
                input_path = future_to_file[future]
                try:
                    result = future.result()
                    output_files.append(result)
                except Exception as e:
                    logger.error(f"Failed to process {input_path.name}: {e}")
                finally:
                    if progress_bar:
                        progress_bar.update(1)
            
            if progress_bar:
                progress_bar.close()
        
        return output_files


def process_single_file(
    input_file: Union[str, Path],
    output_file: Optional[Union[str, Path]] = None,
    engine: str = None
) -> Path:
    """
    Convenience function to process a single file.
    
    Args:
        input_file: Path to input file
        output_file: Optional output file path
        engine: OCR engine to use
        
    Returns:
        Path to output file
    """
    processor = DocumentProcessor(engine)
    return processor.process_file(input_file, output_file)


def process_directory(
    input_dir: Union[str, Path] = None,
    output_dir: Union[str, Path] = None,
    engine: str = None
) -> List[Path]:
    """
    Convenience function to process all files in a directory.
    
    Args:
        input_dir: Input directory
        output_dir: Output directory
        engine: OCR engine to use
        
    Returns:
        List of output file paths
    """
    processor = DocumentProcessor(engine)
    return processor.process_directory(input_dir, output_dir)
