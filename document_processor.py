"""
Document Processor Module

Responsible for extracting text from supported document formats (.txt, .pdf).
Provides a unified interface for text extraction with metadata preservation.
"""

from pathlib import Path
from typing import Optional
from dataclasses import dataclass


@dataclass
class DocumentContent:
    """Container for extracted document content with metadata."""
    text: str
    source_path: Path
    page_count: int
    char_count: int
    extraction_method: str


class DocumentProcessorError(Exception):
    """Custom exception for document processing errors."""
    pass


def validate_file(file_path: str) -> Path:
    """
    Validate that a file exists and has a supported extension.
    
    Args:
        file_path: Path to the file as a string.
        
    Returns:
        Path object for the validated file.
        
    Raises:
        DocumentProcessorError: If file doesn't exist or has unsupported extension.
    """
    path = Path(file_path)
    
    if not path.exists():
        raise DocumentProcessorError(f"File not found: {file_path}")
    
    if not path.is_file():
        raise DocumentProcessorError(f"Path is not a file: {file_path}")
    
    supported_extensions = {'.txt', '.pdf'}
    if path.suffix.lower() not in supported_extensions:
        raise DocumentProcessorError(
            f"Unsupported file format: {path.suffix}. "
            f"Supported formats: {', '.join(supported_extensions)}"
        )
    
    return path


def extract_text_from_txt(file_path: Path) -> DocumentContent:
    """
    Extract text from a plain text file.
    
    Handles different text encodings by trying common ones.
    Preserves paragraph structure.
    
    Args:
        file_path: Path to the .txt file.
        
    Returns:
        DocumentContent with extracted text and metadata.
        
    Raises:
        DocumentProcessorError: If file cannot be read or is empty.
    """
    # Try common encodings in order
    encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']
    text = None
    
    for encoding in encodings:
        try:
            text = file_path.read_text(encoding=encoding)
            break
        except UnicodeDecodeError:
            continue
    
    if text is None:
        raise DocumentProcessorError(f"Could not decode text file: {file_path}")
    
    if not text.strip():
        raise DocumentProcessorError(f"Text file is empty: {file_path}")
    
    return DocumentContent(
        text=text,
        source_path=file_path,
        page_count=1,
        char_count=len(text),
        extraction_method="txt_direct_read"
    )


def extract_text_from_pdf(file_path: Path) -> DocumentContent:
    """
    Extract text from a PDF file using pypdf.
    
    Preserves page boundaries by including page markers.
    Detects scanned/image-only PDFs with no extractable text.
    
    Args:
        file_path: Path to the .pdf file.
        
    Returns:
        DocumentContent with extracted text and metadata.
        
    Raises:
        DocumentProcessorError: If PDF cannot be read or has no extractable text.
    """
    try:
        from pypdf import PdfReader
    except ImportError:
        raise DocumentProcessorError(
            "pypdf library not installed. Run: pip install pypdf"
        )
    
    try:
        reader = PdfReader(file_path)
    except Exception as e:
        raise DocumentProcessorError(f"Could not read PDF file: {e}")
    
    if len(reader.pages) == 0:
        raise DocumentProcessorError("PDF has no pages")
    
    # Extract text from each page
    page_texts = []
    total_chars = 0
    
    for i, page in enumerate(reader.pages):
        try:
            page_text = page.extract_text()
        except Exception:
            page_text = ""
        
        if page_text:
            page_texts.append(f"--- PAGE {i + 1} ---\n{page_text}")
            total_chars += len(page_text)
    
    full_text = "\n\n".join(page_texts)
    
    # Check for scanned/image-only PDFs (very little or no text extracted)
    if total_chars < 100:
        raise DocumentProcessorError(
            "PDF appears to be scanned or image-based (no selectable text found). "
            "OCR support is not currently implemented. "
            "Please use a text-based PDF or provide a .txt file instead."
        )
    
    return DocumentContent(
        text=full_text,
        source_path=file_path,
        page_count=len(reader.pages),
        char_count=total_chars,
        extraction_method="pypdf_extraction"
    )


def extract_document(file_path: str) -> DocumentContent:
    """
    Main entry point for document extraction.
    
    Automatically detects file type and routes to appropriate extractor.
    
    Args:
        file_path: Path to the document file.
        
    Returns:
        DocumentContent with extracted text and metadata.
        
    Raises:
        DocumentProcessorError: For any validation or extraction failure.
    """
    path = validate_file(file_path)
    
    if path.suffix.lower() == '.txt':
        return extract_text_from_txt(path)
    elif path.suffix.lower() == '.pdf':
        return extract_text_from_pdf(path)
    else:
        # This should never be reached due to validate_file, but safety first
        raise DocumentProcessorError(f"Unsupported file type: {path.suffix}")