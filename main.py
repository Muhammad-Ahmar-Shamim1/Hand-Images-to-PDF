"""
Example Usage Script for PDF OCR Extraction System.

This script demonstrates various ways to use the OCR extraction system,
including single file processing, batch processing, and custom configurations.
"""

import logging
from pathlib import Path

# Import the processor
from processor import DocumentProcessor, process_single_file, process_directory
from config import Config

# Setup logging to see what's happening
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def example_1_process_single_pdf():
    """Example 1: Process a single PDF file."""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Processing a Single PDF File")
    print("=" * 60)
    
    # Path to your PDF file
    input_file = "input/sample_document.pdf"
    
    # Optional: specify output file path
    output_file = "output/sample_document_extracted.txt"
    
    try:
        # Process the file
        result = process_single_file(input_file, output_file)
        print(f"\n✓ Success! Output saved to: {result}")
    except FileNotFoundError:
        print(f"\n✗ Error: File not found. Please place your PDF in: {input_file}")
    except Exception as e:
        print(f"\n✗ Error: {e}")


def example_2_process_single_image():
    """Example 2: Process a single image file."""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Processing a Single Image File")
    print("=" * 60)
    
    # Path to your image file
    input_file = "input/scanned_page.jpg"
    
    try:
        # Process the file (output path is auto-generated)
        result = process_single_file(input_file)
        print(f"\n✓ Success! Output saved to: {result}")
    except FileNotFoundError:
        print(f"\n✗ Error: File not found. Please place your image in: {input_file}")
    except Exception as e:
        print(f"\n✗ Error: {e}")


def example_3_process_directory():
    """Example 3: Process all files in input directory."""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Processing All Files in Input Directory")
    print("=" * 60)
    
    try:
        # Process all valid files in input directory
        results = process_directory()
        
        if results:
            print(f"\n✓ Successfully processed {len(results)} files:")
            for result in results:
                print(f"  - {result.name}")
        else:
            print("\n⚠ No files found in input directory.")
            print(f"  Please place PDF or image files in: {Config.INPUT_DIR}")
    except Exception as e:
        print(f"\n✗ Error: {e}")


def example_4_batch_processing():
    """Example 4: Process specific files in batch."""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Batch Processing Specific Files")
    print("=" * 60)
    
    # List of files to process
    input_files = [
        "input/document1.pdf",
        "input/document2.pdf",
        "input/scanned_notes.jpg",
    ]
    
    try:
        # Create processor
        processor = DocumentProcessor()
        
        # Process batch (parallel=True for faster processing)
        results = processor.process_batch(input_files, parallel=True)
        
        if results:
            print(f"\n✓ Successfully processed {len(results)} files:")
            for result in results:
                print(f"  - {result.name}")
    except Exception as e:
        print(f"\n✗ Error: {e}")


def example_5_use_easyocr():
    """Example 5: Use EasyOCR for handwritten text."""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: Using EasyOCR for Handwritten Text")
    print("=" * 60)
    
    # Path to handwritten notes
    input_file = "input/handwritten_notes.pdf"
    
    try:
        # Create processor with EasyOCR engine
        processor = DocumentProcessor(engine="easyocr")
        
        # Process the file
        result = processor.process_file(input_file)
        print(f"\n✓ Success! Output saved to: {result}")
        print("\nNote: EasyOCR is slower but better for handwritten text.")
    except FileNotFoundError:
        print(f"\n✗ Error: File not found: {input_file}")
    except Exception as e:
        print(f"\n✗ Error: {e}")


def example_6_custom_configuration():
    """Example 6: Process with custom configuration."""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Custom Configuration")
    print("=" * 60)
    
    # Modify configuration temporarily
    original_dpi = Config.DPI
    original_mcq = Config.DETECT_MCQS
    
    try:
        # Increase DPI for better quality (slower)
        Config.DPI = 400
        
        # Disable MCQ detection if not needed
        Config.DETECT_MCQS = False
        
        print(f"Custom settings: DPI={Config.DPI}, MCQ Detection={Config.DETECT_MCQS}")
        
        # Process file
        input_file = "input/high_quality_scan.pdf"
        result = process_single_file(input_file)
        
        print(f"\n✓ Success! Output saved to: {result}")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
    finally:
        # Restore original configuration
        Config.DPI = original_dpi
        Config.DETECT_MCQS = original_mcq


def example_7_check_setup():
    """Example 7: Check if system is properly configured."""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: System Configuration Check")
    print("=" * 60)
    
    print("\nChecking system configuration...")
    
    # Check directories
    print(f"\n1. Directories:")
    print(f"   Input:  {Config.INPUT_DIR} {'✓' if Config.INPUT_DIR.exists() else '✗ (will be created)'}")
    print(f"   Output: {Config.OUTPUT_DIR} {'✓' if Config.OUTPUT_DIR.exists() else '✗ (will be created)'}")
    
    # Check Tesseract
    print(f"\n2. Tesseract OCR:")
    if Config.validate_tesseract():
        print(f"   ✓ Tesseract found")
    else:
        print(f"   ✗ Tesseract not found")
        print(f"   Please install from: https://github.com/UB-Mannheim/tesseract/wiki")
    
    # Check Python packages
    print(f"\n3. Python Packages:")
    
    packages = {
        'pytesseract': 'Tesseract wrapper',
        'pdf2image': 'PDF to image conversion',
        'PIL': 'Image processing',
        'cv2': 'OpenCV for preprocessing',
        'numpy': 'Numerical operations',
    }
    
    for package, description in packages.items():
        try:
            __import__(package)
            print(f"   ✓ {package:15} - {description}")
        except ImportError:
            print(f"   ✗ {package:15} - {description} (NOT INSTALLED)")
    
    # Check optional packages
    print(f"\n4. Optional Packages:")
    try:
        import easyocr
        print(f"   ✓ easyocr - Alternative OCR engine")
    except ImportError:
        print(f"   ○ easyocr - Alternative OCR engine (optional)")
    
    try:
        import tqdm
        print(f"   ✓ tqdm - Progress bars")
    except ImportError:
        print(f"   ○ tqdm - Progress bars (optional)")
    
    print("\n" + "=" * 60)


def main():
    """Main function to run examples."""
    print("\n" + "=" * 70)
    print(" PDF OCR EXTRACTION SYSTEM - EXAMPLE USAGE")
    print("=" * 70)
    
    # First, check system configuration
    example_7_check_setup()
    
    print("\n\nAvailable Examples:")
    print("  1. Process a single PDF file")
    print("  2. Process a single image file")
    print("  3. Process all files in input directory")
    print("  4. Batch processing specific files")
    print("  5. Use EasyOCR for handwritten text")
    print("  6. Custom configuration")
    print("  7. Check system setup (already run above)")
    print("  0. Run all examples")
    
    choice = input("\nEnter example number to run (or press Enter to skip): ").strip()
    
    if choice == "1":
        example_1_process_single_pdf()
    elif choice == "2":
        example_2_process_single_image()
    elif choice == "3":
        example_3_process_directory()
    elif choice == "4":
        example_4_batch_processing()
    elif choice == "5":
        example_5_use_easyocr()
    elif choice == "6":
        example_6_custom_configuration()
    elif choice == "0":
        example_1_process_single_pdf()
        example_2_process_single_image()
        example_3_process_directory()
        example_4_batch_processing()
        example_5_use_easyocr()
        example_6_custom_configuration()
    
    print("\n" + "=" * 70)
    print(" For more information, see README.md")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
