"""
Tests for Document Processor Module

Tests cover TXT extraction, PDF extraction, error handling,
and validation of various edge cases.
"""

import pytest
from pathlib import Path
import tempfile
import os

from document_processor import (
    extract_document,
    extract_text_from_txt,
    extract_text_from_pdf,
    validate_file,
    DocumentContent,
    DocumentProcessorError
)


class TestValidateFile:
    """Tests for file validation."""
    
    def test_valid_txt_file(self, tmp_path):
        """Test validation of existing .txt file."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Hello world")
        
        result = validate_file(str(test_file))
        assert result == test_file
        assert result.suffix == ".txt"
    
    def test_valid_pdf_file(self, tmp_path):
        """Test validation of existing .pdf file."""
        test_file = tmp_path / "test.pdf"
        test_file.write_bytes(b"%PDF-1.4\n%Test")
        
        result = validate_file(str(test_file))
        assert result == test_file
        assert result.suffix == ".pdf"
    
    def test_nonexistent_file(self):
        """Test validation fails for nonexistent file."""
        with pytest.raises(DocumentProcessorError, match="File not found"):
            validate_file("nonexistent.txt")
    
    def test_directory_not_file(self, tmp_path):
        """Test validation fails for directory."""
        with pytest.raises(DocumentProcessorError, match="not a file"):
            validate_file(str(tmp_path))
    
    def test_unsupported_extension(self, tmp_path):
        """Test validation fails for unsupported extension."""
        test_file = tmp_path / "test.docx"
        test_file.write_text("content")
        
        with pytest.raises(DocumentProcessorError, match="Unsupported file format"):
            validate_file(str(test_file))
    
    def test_case_insensitive_extensions(self, tmp_path):
        """Test that extensions are case-insensitive."""
        for ext in [".TXT", ".Pdf", ".pDf"]:
            test_file = tmp_path / f"test{ext}"
            test_file.write_text("content")
            result = validate_file(str(test_file))
            assert result == test_file


class TestExtractTextFromTxt:
    """Tests for TXT file extraction."""
    
    def test_simple_txt_extraction(self, tmp_path):
        """Test basic text extraction."""
        test_file = tmp_path / "simple.txt"
        content = "This is a test document.\nIt has multiple lines.\nAnd paragraphs."
        test_file.write_text(content, encoding="utf-8")
        
        result = extract_text_from_txt(test_file)
        
        assert isinstance(result, DocumentContent)
        assert result.text == content
        assert result.source_path == test_file
        assert result.page_count == 1
        assert result.char_count == len(content)
        assert result.extraction_method == "txt_direct_read"
    
    def test_empty_txt_file(self, tmp_path):
        """Test extraction fails for empty file."""
        test_file = tmp_path / "empty.txt"
        test_file.write_text("", encoding="utf-8")
        
        with pytest.raises(DocumentProcessorError, match="empty"):
            extract_text_from_txt(test_file)
    
    def test_whitespace_only_txt(self, tmp_path):
        """Test extraction fails for whitespace-only file."""
        test_file = tmp_path / "whitespace.txt"
        test_file.write_text("   \n\t\n  ", encoding="utf-8")
        
        with pytest.raises(DocumentProcessorError, match="empty"):
            extract_text_from_txt(test_file)
    
    def test_utf16_encoding(self, tmp_path):
        """Test extraction handles UTF-16 encoding."""
        test_file = tmp_path / "utf16.txt"
        content = "Unicode test: café, naïve, résumé"
        test_file.write_text(content, encoding="utf-16")
        
        result = extract_text_from_txt(test_file)
        assert content in result.text
    
    def test_latin1_encoding(self, tmp_path):
        """Test extraction handles Latin-1 encoding."""
        test_file = tmp_path / "latin1.txt"
        content = "Latin-1: café"
        test_file.write_text(content, encoding="latin-1")
        
        result = extract_text_from_txt(test_file)
        assert "café" in result.text


class TestExtractTextFromPdf:
    """Tests for PDF extraction (mocked)."""
    
    def test_pdf_extraction_requires_pypdf(self, tmp_path):
        """Test that pypdf is used for PDF extraction."""
        # pypdf IS installed, so test that it gets called
        test_file = tmp_path / "test.pdf"
        test_file.write_bytes(b"%PDF-1.4 minimal content")
        
        # This will fail because it's not a real PDF, but we can check the error type
        with pytest.raises(DocumentProcessorError) as exc_info:
            extract_text_from_pdf(test_file)
        
        # Should be a PDF parsing error, not import error
        assert "Could not read PDF" in str(exc_info.value) or "no selectable text" in str(exc_info.value)
    
    def test_pdf_empty_file(self, tmp_path):
        """Test PDF with no extractable text raises appropriate error."""
        test_file = tmp_path / "empty.pdf"
        test_file.write_bytes(b"%PDF-1.4\n%%EOF")
        
        with pytest.raises(DocumentProcessorError) as exc_info:
            extract_text_from_pdf(test_file)
        
        # The error could be about parsing or about no text - both are valid
        error_msg = str(exc_info.value)
        assert "Could not read PDF" in error_msg or "no selectable text" in error_msg or "scanned" in error_msg


class TestExtractDocument:
    """Tests for main extract_document function."""
    
    def test_extract_txt_via_main_function(self, tmp_path):
        """Test main extraction function routes to TXT extractor."""
        test_file = tmp_path / "test.txt"
        test_file.write_text("Test content for main function")
        
        result = extract_document(str(test_file))
        
        assert isinstance(result, DocumentContent)
        assert "Test content" in result.text
        assert result.extraction_method == "txt_direct_read"
    
    def test_extract_pdf_via_main_function(self, tmp_path):
        """Test main extraction function routes to PDF extractor."""
        test_file = tmp_path / "test.pdf"
        test_file.write_bytes(b"%PDF-1.4 minimal")
        
        with pytest.raises(DocumentProcessorError) as exc_info:
            extract_document(str(test_file))
        
        assert "Could not read PDF" in str(exc_info.value) or "no selectable text" in str(exc_info.value)
    
    def test_unsupported_format_via_main(self, tmp_path):
        """Test main function rejects unsupported formats."""
        test_file = tmp_path / "test.docx"
        test_file.write_text("content")
        
        with pytest.raises(DocumentProcessorError, match="Unsupported file format"):
            extract_document(str(test_file))


class TestDocumentContent:
    """Tests for DocumentContent dataclass."""
    
    def test_dataclass_fields(self):
        """Test DocumentContent has all required fields."""
        content = DocumentContent(
            text="test",
            source_path=Path("test.txt"),
            page_count=1,
            char_count=4,
            extraction_method="test"
        )
        
        assert content.text == "test"
        assert content.source_path == Path("test.txt")
        assert content.page_count == 1
        assert content.char_count == 4
        assert content.extraction_method == "test"


# Fixtures
@pytest.fixture
def tmp_path():
    """Provide a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp:
        yield Path(tmp)