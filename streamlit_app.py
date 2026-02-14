"""
Streamlit Web Interface for PDF OCR Extraction System - FAST VERSION.
Complete working system with Fast Processing support.
"""

import streamlit as st
import tempfile
import logging
from pathlib import Path
from io import BytesIO

from processor import DocumentProcessor
from config import Config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="PDF OCR Extractor - Fast",
    page_icon="📄",
    layout="wide"
)

# Initialize session state
if 'processing_success' not in st.session_state:
    st.session_state.processing_success = False
    st.session_state.extracted_text = ""
    st.session_state.file_stem = ""
    st.session_state.source_filename = ""

# Sidebar
st.sidebar.title("⚙️ Settings")
ocr_engine = st.sidebar.selectbox(
    "OCR Engine",
    ["tesseract", "easyocr"],
    help="Tesseract=Fast | EasyOCR=Accurate"
)

fast_mode = st.sidebar.checkbox("⚡ Fast Mode", value=True, help="50% faster (recommended)")

if fast_mode:
    st.sidebar.success("✅ Fast Mode: 150 DPI, No Denoising")
else:
    st.sidebar.info("🎯 Quality Mode: 300 DPI, Full Processing")

st.sidebar.markdown("---")
st.sidebar.info("**Extract text from PDFs\nDownload as TXT or DOCX**")

# Main header
st.title("📄 PDF OCR Extractor")
st.markdown("Fast & Accurate Text Extraction | Download TXT or Word")

# Create tabs
tab1, tab2, tab3 = st.tabs(["Upload & Extract", "Results", "Info"])

# ===== TAB 1: UPLOAD & EXTRACT =====
with tab1:
    st.subheader("📤 Upload Your PDF")
    uploaded_file = st.file_uploader("Choose PDF file", type=["pdf"])
    
    if uploaded_file:
        col1, col2 = st.columns([1, 1])
        with col1:
            st.metric("File Size", f"{uploaded_file.size/(1024*1024):.2f} MB")
        with col2:
            st.metric("Mode", "⚡ Fast" if fast_mode else "🎯 Quality")
        
        if st.button("🚀 Extract Text Now", use_container_width=True):
            with st.spinner("Processing... ⏳"):
                try:
                    with tempfile.TemporaryDirectory() as temp_dir:
                        temp_dir = Path(temp_dir)
                        
                        # Save file
                        input_path = temp_dir / uploaded_file.name
                        with open(input_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())
                        
                        # Save config
                        original_dpi = Config.DPI
                        original_denoise = Config.DENOISE
                        
                        # Apply fast mode
                        if fast_mode:
                            Config.DPI = 150
                            Config.DENOISE = False
                        
                        try:
                            # Progress
                            pb = st.progress(0)
                            status = st.empty()
                            
                            status.text("📄 Loading PDF...")
                            pb.progress(20)
                            
                            # Extract
                            processor = DocumentProcessor(engine=ocr_engine)
                            file_stem = Path(uploaded_file.name).stem
                            output_path = temp_dir / f"{file_stem}_extracted.txt"
                            
                            status.text("🔍 Extracting text...")
                            pb.progress(50)
                            
                            extracted_path = processor.process_file(input_path, output_path)
                            
                            status.text("✅ Formatting...")
                            pb.progress(80)
                            
                            # Read
                            with open(extracted_path, 'r', encoding='utf-8') as f:
                                extracted_text = f.read()
                            
                            pb.progress(100)
                            status.empty()
                            
                            # Save to session
                            st.session_state.extracted_text = extracted_text
                            st.session_state.file_stem = file_stem
                            st.session_state.source_filename = str(uploaded_file.name)
                            st.session_state.processing_success = True
                            
                            st.success("✅ Done! View results →")
                            st.balloons()
                        
                        finally:
                            Config.DPI = original_dpi
                            Config.DENOISE = original_denoise
                
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    st.session_state.processing_success = False
    else:
        st.info("👆 Upload a PDF to begin")

# ===== TAB 2: RESULTS & DOWNLOADS =====
with tab2:
    if st.session_state.processing_success:
        text = st.session_state.extracted_text
        name = st.session_state.file_stem
        source = st.session_state.source_filename
        
        # Display text
        st.subheader("📝 Extracted Text")
        st.text_area("Content", value=text, height=300, disabled=True)
        
        # Downloads
        st.subheader("⬇️ Download Options")
        col1, col2 = st.columns(2)
        
        with col1:
            txt_data = text.encode('utf-8')
            st.download_button(
                "📄 Download TXT",
                data=txt_data,
                file_name=f"{name}_extracted.txt",
                mime="text/plain",
                use_container_width=True
            )
        
        with col2:
            try:
                from docx import Document
                from docx.enum.text import WD_ALIGN_PARAGRAPH
                
                docx_buffer = BytesIO()
                doc = Document()
                
                # Title
                title = doc.add_paragraph("Extracted Text from PDF")
                title.style = 'Heading 1'
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # Source
                info = doc.add_paragraph()
                info.add_run("Source: ").bold = True
                info.add_run(source)
                
                doc.add_paragraph("_" * 80)
                
                # Content
                for line in text.split('\n'):
                    doc.add_paragraph(line if line.strip() else "")
                
                doc.save(docx_buffer)
                docx_buffer.seek(0)
                
                st.download_button(
                    "📘 Download DOCX",
                    data=docx_buffer.getvalue(),
                    file_name=f"{name}_extracted.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True
                )
            except Exception as e:
                st.error(f"Error: {e}")
        
        # Stats
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        col1.metric("Lines", len(text.split('\n')))
        col2.metric("Characters", len(text))
        col3.metric("Size (KB)", f"{len(text)/1024:.1f}")
    else:
        st.info("👈 Extract text first to see results")

# ===== TAB 3: INFO =====
with tab3:
    st.subheader("ℹ️ About This Tool")
    
    st.markdown("""
    ### ⚡ Features
    - **Fast Processing** - 50% faster with optimized mode
    - **Tesseract & EasyOCR** - Choose your preferred engine
    - **TXT & DOCX Export** - Download in multiple formats
    - **MCQ Detection** - Auto-format multiple choice questions
    
    ### 📋 How to Use
    1. Upload a PDF file
    2. Choose OCR engine
    3. Enable Fast Mode for large files (2+ MB)
    4. Click Extract
    5. Download results
    
    ### ⚡ Fast Mode
    - **DPI:** 150 (vs 300 normal) = 2x faster scanning
    - **Denoising:** Disabled = Skip preprocessing
    - **Speed:** 50% faster total
    - **Quality:** Still accurate for most PDFs
    
    ### 🔧 OCR Engines
    - **Tesseract**: Fastest, good for printed
    - **EasyOCR**: Better for handwriting, slower
    
    ### 📁 Supported Formats
    - PDF documents
    - JPG, PNG, BMP, TIFF images
    - Multi-page PDFs
    
    ### 💡 Tips
    - Use Fast Mode for files > 2 MB
    - Use Tesseract for best speed
    - Disable MCQ if not needed
    """)

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #666; font-size: 0.85rem;'>"
    "PDF OCR Extractor v1.0 | Fast Processing Edition"
    "</div>",
    unsafe_allow_html=True
)
