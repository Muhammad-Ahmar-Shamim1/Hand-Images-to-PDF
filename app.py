"""
Flask API for PDF OCR Extraction - Vercel Compatible.
Simple REST API wrapper for the PDF OCR Extraction System.
"""

import os
import tempfile
from pathlib import Path
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import logging

# Import existing modules
from processor import DocumentProcessor
from config import Config

# Setup
app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure directories exist
Config.create_directories()


@app.route('/', methods=['GET'])
def home():
    """Home endpoint"""
    return jsonify({
        "status": "online",
        "service": "PDF OCR Extraction API",
        "version": "1.0",
        "endpoints": {
            "POST /api/extract": "Extract text from PDF",
            "GET /api/health": "Health check"
        }
    })


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": str(Path(__file__).stat().st_mtime)
    })


@app.route('/api/extract', methods=['POST'])
def extract():
    """
    Extract text from uploaded PDF.
    
    Request:
        - file: PDF file (form-data)
        - engine: 'tesseract' or 'easyocr' (optional, default='tesseract')
        - fast_mode: true/false (optional, default=true)
    
    Response:
        {
            "status": "success",
            "text": "extracted text",
            "filename": "original_filename",
            "size": length
        }
    """
    try:
        # Validate request
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({"error": "Only PDF files supported"}), 400
        
        # Get parameters
        engine = request.form.get('engine', 'tesseract')
        fast_mode = request.form.get('fast_mode', 'true').lower() == 'true'
        
        # Create temp directory
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_dir = Path(temp_dir)
            
            # Save uploaded file
            input_path = temp_dir / file.filename
            file.save(input_path)
            
            # Apply fast mode
            original_dpi = Config.DPI
            original_denoise = Config.DENOISE
            
            if fast_mode:
                Config.DPI = 150
                Config.DENOISE = False
                logger.info("Fast mode enabled")
            
            try:
                # Extract text
                logger.info(f"Processing {file.filename} with {engine}")
                processor = DocumentProcessor(engine=engine)
                output_path = temp_dir / f"{Path(file.filename).stem}_extracted.txt"
                
                # Process
                extracted_path = processor.process_file(input_path, output_path)
                
                # Read result
                with open(extracted_path, 'r', encoding='utf-8') as f:
                    extracted_text = f.read()
                
                logger.info(f"Successfully extracted {len(extracted_text)} characters")
                
                return jsonify({
                    "status": "success",
                    "text": extracted_text,
                    "filename": file.filename,
                    "size": len(extracted_text),
                    "lines": len(extracted_text.split('\n')),
                    "mode": "fast" if fast_mode else "quality"
                })
            
            finally:
                # Restore config
                Config.DPI = original_dpi
                Config.DENOISE = original_denoise
    
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500


@app.route('/api/extract/docx', methods=['POST'])
def extract_docx():
    """Extract and return as DOCX file"""
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No file provided"}), 400
        
        file = request.files['file']
        engine = request.form.get('engine', 'tesseract')
        fast_mode = request.form.get('fast_mode', 'true').lower() == 'true'
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_dir = Path(temp_dir)
            
            # Save file
            input_path = temp_dir / file.filename
            file.save(input_path)
            
            # Apply config
            original_dpi = Config.DPI
            original_denoise = Config.DENOISE
            
            if fast_mode:
                Config.DPI = 150
                Config.DENOISE = False
            
            try:
                # Extract
                processor = DocumentProcessor(engine=engine)
                output_path = temp_dir / f"{Path(file.filename).stem}_extracted.txt"
                extracted_path = processor.process_file(input_path, output_path)
                
                with open(extracted_path, 'r', encoding='utf-8') as f:
                    text = f.read()
                
                # Create DOCX
                from docx import Document
                from docx.enum.text import WD_ALIGN_PARAGRAPH
                
                docx_path = temp_dir / f"{Path(file.filename).stem}_extracted.docx"
                doc = Document()
                
                # Header
                title = doc.add_paragraph("Extracted Text from PDF")
                title.style = 'Heading 1'
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                info = doc.add_paragraph()
                info.add_run("Source: ").bold = True
                info.add_run(file.filename)
                
                doc.add_paragraph("_" * 80)
                
                # Content
                for line in text.split('\n'):
                    doc.add_paragraph(line if line.strip() else "")
                
                doc.save(docx_path)
                
                return send_file(
                    docx_path,
                    mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    as_attachment=True,
                    download_name=f"{Path(file.filename).stem}_extracted.docx"
                )
            
            finally:
                Config.DPI = original_dpi
                Config.DENOISE = original_denoise
    
    except Exception as e:
        logger.error(f"Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    """404 handler"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(error):
    """500 handler"""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
