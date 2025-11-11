"""OCR service for text extraction from images and PDFs."""
import io
from PIL import Image
import pytesseract
import fitz  # PyMuPDF
import pdfplumber
import structlog

logger = structlog.get_logger()


def extract_from_image(image_bytes: bytes, langs: str = "eng") -> str:
    """Extract text from image using Tesseract."""
    try:
        image = Image.open(io.BytesIO(image_bytes))
        text = pytesseract.image_to_string(image, lang=langs)
        return text.strip()
    except Exception as e:
        logger.error("ocr_image_failed", error=str(e))
        return ""


def extract_from_pdf(pdf_bytes: bytes, use_ocr: bool = True, langs: str = "eng") -> str:
    """
    Extract text from PDF with OCR fallback.
    
    Strategy:
    1. Try pdfplumber for embedded text
    2. If minimal text and OCR enabled, use PyMuPDF + Tesseract
    """
    # Try pdfplumber first
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            text = "\n\n".join([page.extract_text() or "" for page in pdf.pages])
            if text.strip() and len(text.strip()) > 100:
                logger.info("pdf_text_extracted", method="pdfplumber")
                return text.strip()
    except Exception as e:
        logger.warning("pdfplumber_failed", error=str(e))
    
    # OCR fallback
    if not use_ocr:
        return ""
    
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        texts = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
            img_bytes = pix.tobytes("png")
            page_text = extract_from_image(img_bytes, langs)
            if page_text:
                texts.append(page_text)
        
        doc.close()
        logger.info("pdf_text_extracted", method="ocr", pages=len(texts))
        return "\n\n".join(texts)
    except Exception as e:
        logger.error("ocr_pdf_failed", error=str(e))
        return ""

