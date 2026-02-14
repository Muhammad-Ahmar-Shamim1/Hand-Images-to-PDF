# 🔧 System Setup Guide - Missing Dependencies

## ⚠️ Current Status

The OCR extraction system is **almost ready**, but requires two system dependencies to be installed:

### ✅ Already Installed
- Python packages (pytesseract, pdf2image, Pillow, opencv-python, numpy, tqdm)

### ❌ Missing System Dependencies

#### 1. Tesseract OCR (Required)
**What it does:** Performs the actual text recognition from images

**Windows Installation:**
1. Download the installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Run `tesseract-ocr-w64-setup-5.3.3.20231005.exe` (or latest version)
3. During installation, note the installation path (usually `C:\Program Files\Tesseract-OCR`)
4. **Option A:** Add to PATH during installation (recommended)
5. **Option B:** Update `config.py` line 19 with your installation path

#### 2. Poppler (Required for PDF Processing)
**What it does:** Converts PDF pages to images so OCR can process them

**Windows Installation:**
1. Download from: https://github.com/oschwartz10612/poppler-windows/releases/
2. Download `Release-XX.XX.X-0.zip` (latest version)
3. Extract to a folder, e.g., `C:\poppler`
4. Add the `bin` folder to your system PATH:
   - Right-click "This PC" → Properties → Advanced System Settings
   - Click "Environment Variables"
   - Under "System Variables", find "Path" and click "Edit"
   - Click "New" and add: `C:\poppler\Library\bin` (or wherever you extracted it)
   - Click OK on all dialogs
5. **Restart your terminal/PowerShell** for PATH changes to take effect

---

## 🚀 Quick Installation Steps

### Step 1: Install Tesseract
```powershell
# Download and run the installer
# https://github.com/UB-Mannheim/tesseract/wiki
```

### Step 2: Install Poppler
```powershell
# Download from: https://github.com/oschwartz10612/poppler-windows/releases/
# Extract to C:\poppler
# Add C:\poppler\Library\bin to PATH
```

### Step 3: Verify Installation
```powershell
# Open a NEW PowerShell window (to load updated PATH)
tesseract --version
pdfinfo -v
```

If both commands work, you're ready!

### Step 4: Run the Test
```powershell
cd "d:\PDF Project"
python test_extraction.py
```

---

## 🎯 What Happened

When you ran the test, the system tried to process your PDF file `paeds mcqs.pdf` but encountered this error:

```
PDFInfoNotInstalledError: Unable to get page count. Is poppler installed and in PATH?
```

This means:
- ✅ Your PDF file was successfully copied to `d:\PDF Project\input\paeds_mcqs.pdf`
- ✅ Python packages are installed correctly
- ❌ Poppler is not installed (needed to convert PDF to images)
- ❌ Tesseract might not be installed (needed for OCR)

---

## 📝 Alternative: Test with Images First

If you want to test the system immediately without installing Poppler, you can:

1. **Convert your PDF to images** using an online tool or screenshot
2. **Save the images** (JPG/PNG) to `d:\PDF Project\input\`
3. **Run the extraction** on images (doesn't require Poppler)

```python
from processor import process_single_file

# Process an image instead of PDF
result = process_single_file("input/page1.jpg")
```

---

## 🔍 Troubleshooting

### "Tesseract not found"
- Make sure Tesseract is installed
- Check if `tesseract --version` works in a NEW terminal
- Update `config.py` line 19 with the correct path

### "Poppler not found"
- Make sure Poppler is extracted
- Add the `bin` folder to PATH
- Restart your terminal/PowerShell
- Check if `pdfinfo -v` works

### "Poor OCR accuracy"
- Increase DPI in `config.py`: `DPI = 400`
- Enable preprocessing: `ENHANCE_CONTRAST = True`
- Ensure your PDF scan is clear and high-quality

---

## ✅ After Installation

Once you install Tesseract and Poppler, run:

```powershell
cd "d:\PDF Project"
python test_extraction.py
```

This will:
1. ✅ Process your `paeds mcqs.pdf` file
2. ✅ Extract all text and MCQs
3. ✅ Save the output to `d:\PDF Project\output\paeds_mcqs_extracted.txt`

---

## 📧 Need Help?

If you encounter issues:
1. Check the installation paths are correct
2. Restart your terminal after adding to PATH
3. Verify both tools work: `tesseract --version` and `pdfinfo -v`
4. Check the error messages in the console

---

**Next Step:** Install Tesseract and Poppler using the links above, then run `python test_extraction.py`
