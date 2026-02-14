# PDF OCR Extraction System

A comprehensive Python solution for extracting text and Multiple Choice Questions (MCQs) from scanned PDFs and images using advanced OCR technology. The system preserves original formatting, detects MCQs automatically, and supports both printed and handwritten text.

## ✨ Features

- 📄 **Multi-format Support**: Process PDFs and images (JPG, PNG, BMP, TIFF)
- 🔍 **Dual OCR Engines**: Choose between Tesseract (fast) or EasyOCR (better for handwriting)
- 📝 **MCQ Detection**: Automatically identifies and structures multiple choice questions
- 🎨 **Formatting Preservation**: Maintains headings, spacing, and document structure
- 📑 **Multi-page Processing**: Handles multi-page PDFs efficiently
- ⚡ **Batch Processing**: Process multiple files with optional parallelization
- 🖼️ **Image Preprocessing**: Automatic contrast enhancement, denoising, and sharpening
- 📊 **Progress Tracking**: Visual progress bars for long operations
- 🔧 **Highly Configurable**: Extensive configuration options for customization

## 📋 Requirements

### System Dependencies

1. **Tesseract OCR** (required)
   - **Windows**: Download from [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **Mac**: `brew install tesseract`

2. **Poppler** (required for PDF processing)
   - **Windows**: Download from [poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases/)
   - **Linux**: `sudo apt-get install poppler-utils`
   - **Mac**: `brew install poppler`

### Python Dependencies

Install Python packages:

```bash
pip install -r requirements.txt
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download the project
cd "d:/PDF Project"

# Install Python dependencies
pip install -r requirements.txt

# Install system dependencies (see Requirements section above)
```

### 2. Basic Usage

```python
from processor import process_single_file

# Process a single PDF
result = process_single_file("input/document.pdf")
print(f"Output saved to: {result}")
```

### 3. Run Examples

```bash
python main.py
```

This will show a system configuration check and menu of examples to try.

## 📖 Usage Examples

### Process a Single PDF

```python
from processor import process_single_file

# Process PDF with default settings
output_path = process_single_file("input/my_document.pdf")
```

### Process a Single Image

```python
from processor import process_single_file

# Process scanned image
output_path = process_single_file("input/scanned_page.jpg")
```

### Process All Files in Directory

```python
from processor import process_directory

# Process all PDFs and images in input folder
results = process_directory()
print(f"Processed {len(results)} files")
```

### Batch Processing with Parallel Execution

```python
from processor import DocumentProcessor

processor = DocumentProcessor()

files = ["input/doc1.pdf", "input/doc2.pdf", "input/scan.jpg"]
results = processor.process_batch(files, parallel=True)
```

### Use EasyOCR for Handwritten Text

```python
from processor import DocumentProcessor

# EasyOCR is better for handwritten content
processor = DocumentProcessor(engine="easyocr")
result = processor.process_file("input/handwritten_notes.pdf")
```

### Custom Configuration

```python
from config import Config
from processor import process_single_file

# Increase DPI for better quality
Config.DPI = 400

# Disable MCQ detection if not needed
Config.DETECT_MCQS = False

# Process with custom settings
result = process_single_file("input/document.pdf")
```

## ⚙️ Configuration

Edit `config.py` to customize behavior:

### OCR Engine Settings

```python
OCR_ENGINE = "tesseract"  # or "easyocr"
TESSERACT_LANG = "eng"    # Language code
EASYOCR_LANG = ["en"]     # Language list
```

### Image Processing

```python
DPI = 300                 # Image resolution (higher = better quality)
ENHANCE_CONTRAST = True   # Improve image contrast
DENOISE = True            # Remove noise
SHARPEN = False           # Sharpen blurry images
```

### MCQ Detection

```python
DETECT_MCQS = True        # Enable MCQ detection
MCQ_QUESTION_PATTERNS = [
    r'^\s*Q\.?\s*\d+',    # Q1, Q.1
    r'^\s*Question\s+\d+', # Question 1
    r'^\s*\d+\.',         # 1.
]
MCQ_OPTION_PATTERNS = [
    r'^\s*[A-Ea-e][\).\]:]', # A) A. A]
    r'^\s*\([A-Ea-e]\)',     # (A)
]
```

### Output Settings

```python
ADD_METADATA = True       # Add file metadata to output
ADD_PAGE_NUMBERS = True   # Add page numbers
PRESERVE_FORMATTING = True # Preserve headings and spacing
```

## 📁 Project Structure

```
d:/PDF Project/
├── config.py              # Configuration settings
├── utils.py               # Helper functions
├── mcq_detector.py        # MCQ detection logic
├── pdf_ocr_extractor.py   # Core OCR engine
├── output_formatter.py    # Output formatting
├── processor.py           # Main processing orchestrator
├── main.py                # Example usage script
├── requirements.txt       # Python dependencies
├── README.md              # This file
├── input/                 # Place input files here
└── output/                # Extracted text output
```

## 🎯 Output Format

The system generates well-structured `.txt` files with:

1. **Metadata Section** (optional)
   - Source file name
   - Extraction date and time
   - OCR engine used
   - Page count

2. **Main Content**
   - Preserved formatting and structure
   - Enhanced headings with visual separators
   - Original spacing and indentation

3. **MCQ Section** (if detected)
   - Structured questions with numbers
   - Formatted options (A, B, C, D, E)
   - Answer keys (if present)

### Example Output

```
============================================================
DOCUMENT METADATA
============================================================
Source File: sample_exam.pdf
Extraction Date: 2026-02-14 15:54:27
OCR Engine: TESSERACT
Total Pages: 3
============================================================

============================================================
PAGE 1
============================================================

============================================================
INTRODUCTION TO PYTHON
============================================================

Python is a high-level programming language...

============================================================
MULTIPLE CHOICE QUESTIONS
============================================================

Q1. What is Python?
   A) A programming language
   B) A snake
   C) An operating system
   D) A database
   Answer: A

Q2. Which keyword is used to define a function?
   A) func
   B) def
   C) function
   D) define
   Answer: B
```

## 🔧 Troubleshooting

### Tesseract Not Found

**Error**: `TesseractNotFoundError`

**Solution**: 
1. Install Tesseract OCR (see Requirements)
2. Update `Config.TESSERACT_CMD` in `config.py` with correct path
3. Or add Tesseract to system PATH

### Poppler Not Found

**Error**: `PDFInfoNotInstalledError` or `PDFPageCountError`

**Solution**:
1. Install Poppler (see Requirements)
2. On Windows, add Poppler's `bin` folder to PATH

### Poor OCR Accuracy

**Solutions**:
1. Increase DPI: `Config.DPI = 400` or higher
2. Enable preprocessing: `Config.ENHANCE_CONTRAST = True`
3. For handwritten text, use EasyOCR: `engine="easyocr"`
4. Ensure input images are clear and high-resolution

### MCQs Not Detected

**Solutions**:
1. Check MCQ format matches patterns in `Config.MCQ_QUESTION_PATTERNS`
2. Add custom patterns for your specific format
3. Ensure questions and options are clearly formatted in source

## 🌟 Best Practices

1. **Input Quality**: Use high-quality scans (300+ DPI) for best results
2. **File Organization**: Place all input files in `input/` folder
3. **Batch Processing**: Use parallel processing for large batches
4. **Engine Selection**: 
   - Use **Tesseract** for printed text (faster)
   - Use **EasyOCR** for handwritten text (more accurate but slower)
5. **Configuration**: Adjust settings based on your specific needs

## 📝 Advanced Usage

### Custom MCQ Patterns

```python
from config import Config

# Add custom question pattern
Config.MCQ_QUESTION_PATTERNS.append(r'^\s*\d+\)')  # 1) format

# Add custom option pattern
Config.MCQ_OPTION_PATTERNS.append(r'^\s*\d+\)')    # 1) 2) 3) format
```

### Process Specific Page Range

```python
from pdf_ocr_extractor import PDFConverter, OCREngine

# Convert specific pages
converter = PDFConverter()
images = converter.pdf_to_images("input/large_doc.pdf")

# Process only pages 1-5
ocr = OCREngine()
texts = ocr.extract_text_from_images(images[0:5])
```

### Custom Output Formatting

```python
from output_formatter import OutputFormatter
from utils import save_text_to_file

formatter = OutputFormatter()

# Process text without MCQ detection
text = "Your extracted text..."
formatted = formatter.format_text(text)

# Save with custom metadata
metadata = {"Custom Field": "Value"}
save_text_to_file(formatted, "output/custom.txt", metadata)
```

## 📄 License

This project is provided as-is for educational and commercial use.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## 📧 Support

For issues or questions:
1. Check the Troubleshooting section
2. Review example usage in `main.py`
3. Check configuration options in `config.py`

## 🎓 Credits

Built with:
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
- [EasyOCR](https://github.com/JaidedAI/EasyOCR)
- [pdf2image](https://github.com/Belval/pdf2image)
- [OpenCV](https://opencv.org/)
- [Pillow](https://python-pillow.org/)

---

**Happy Extracting! 🚀**
