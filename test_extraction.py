"""
Final test script with correct Poppler path.
This will process your paeds mcqs PDF file.
"""

import os
import sys
import logging
from pathlib import Path

print("=" * 70)
print("Configuring System Paths")
print("=" * 70)

# Add Tesseract to PATH
tesseract_path = r"C:\Program Files\Tesseract-OCR"
if os.path.exists(tesseract_path):
    os.environ['PATH'] = tesseract_path + os.pathsep + os.environ['PATH']
    print(f"✓ Added Tesseract to PATH: {tesseract_path}")
else:
    print(f"⚠️  Tesseract not found at: {tesseract_path}")

# Add Poppler to PATH - using the correct path provided by user
poppler_path = r"C:\Program Files\poppler-25.12.0\Library\bin"
if os.path.exists(os.path.join(poppler_path, "pdfinfo.exe")):
    os.environ['PATH'] = poppler_path + os.pathsep + os.environ['PATH']
    print(f"✓ Added Poppler to PATH: {poppler_path}")
else:
    print(f"⚠️  Poppler not found at: {poppler_path}")

print("=" * 70)
print()

# Import after PATH is configured
from processor import process_single_file

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def test_paeds_mcqs():
    """Test extraction on paeds mcqs PDF."""
    print("=" * 70)
    print("Testing PDF OCR Extraction System")
    print("=" * 70)
    
    input_file = Path("input/paeds_mcqs.pdf")
    
    if not input_file.exists():
        print(f"\n❌ Error: File not found at {input_file}")
        print("Please ensure the file is in the input directory.")
        return
    
    print(f"\n📄 Processing: {input_file.name}")
    print("⏳ This may take a moment depending on the PDF size...")
    print("   (Processing: PDF→Images→OCR→MCQ Detection→Formatting)\n")
    
    try:
        # Process the file
        result = process_single_file(input_file)
        
        print("\n" + "=" * 70)
        print("✅ SUCCESS! PDF EXTRACTION COMPLETE")
        print("=" * 70)
        print(f"\n📝 Extracted text saved to:")
        print(f"   {result.absolute()}")
        
        # Show file size
        if result.exists():
            size_kb = result.stat().st_size / 1024
            print(f"\n📊 Output file size: {size_kb:.2f} KB")
            
            # Show first few lines
            print(f"\n📖 Preview of extracted content:")
            print("   " + "-" * 66)
            with open(result, 'r', encoding='utf-8') as f:
                lines = f.readlines()[:15]
                for line in lines:
                    print(f"   {line.rstrip()}")
                if len(lines) >= 15:
                    print("   ... (more content below)")
            print("   " + "-" * 66)
        
        print(f"\n💡 Open the file to see all extracted text and MCQs!")
        print("=" * 70)
        
        return result
        
    except Exception as e:
        print(f"\n❌ Error during extraction: {e}")
        print("\n💡 Troubleshooting:")
        print("   1. Ensure Tesseract is installed and in PATH")
        print("   2. Ensure Poppler binaries are available")
        print("   3. Check that the PDF file is not corrupted")
        logger.exception("Detailed error:")
        return None

if __name__ == "__main__":
    test_paeds_mcqs()
