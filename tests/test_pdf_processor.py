"""
Tests for PDF processor module.
"""
import os
import pytest
import tempfile
from unittest.mock import Mock, patch, mock_open
from src.pdf_processor import read_pdf_pages, split_text_into_chunks

class TestPDFProcessor:
    """Test PDF processor functionality."""
    
    def test_split_text_into_chunks_empty(self):
        """Test splitting empty text."""
        result = split_text_into_chunks("")
        assert result == []
    
    def test_split_text_into_chunks_small(self):
        """Test splitting small text that doesn't need chunking."""
        text = "This is a short text."
        result = split_text_into_chunks(text, chunk_size=100)
        assert len(result) == 1
        assert result[0] == text
    
    def test_split_text_into_chunks_large(self):
        """Test splitting large text into chunks."""
        # Create text that's longer than chunk size
        text = "A " * 300  # 600 characters with spaces
        result = split_text_into_chunks(text, chunk_size=200)
        assert len(result) > 1
        # All chunks should be <= chunk_size
        for chunk in result:
            assert len(chunk) <= 200
    
    def test_split_text_into_chunks_with_break_points(self):
        """Test splitting with natural break points."""
        text = "First sentence. Second sentence. Third sentence."
        result = split_text_into_chunks(text, chunk_size=30)
        # Should break at sentence boundaries
        assert len(result) > 1
    
    @patch('src.pdf_processor.PyPDF2.PdfReader')
    def test_read_pdf_pages_file_not_found(self, mock_pdf_reader):
        """Test reading non-existent PDF file."""
        with pytest.raises(FileNotFoundError):
            read_pdf_pages("nonexistent.pdf", 1, 10)
    
    @patch('src.pdf_processor.PyPDF2.PdfReader')
    def test_read_pdf_pages_invalid_start_page(self, mock_pdf_reader):
        """Test with invalid start page."""
        mock_reader = Mock()
        mock_reader.pages = [Mock()] * 5  # 5 pages
        mock_pdf_reader.return_value = mock_reader
        
        with pytest.raises(ValueError, match="Start page 10 is invalid"):
            read_pdf_pages("test.pdf", 10, 12)
    
    @patch('src.pdf_processor.PyPDF2.PdfReader')
    def test_read_pdf_pages_start_greater_than_end(self, mock_pdf_reader):
        """Test with start page greater than end page."""
        mock_reader = Mock()
        mock_reader.pages = [Mock()] * 10
        mock_pdf_reader.return_value = mock_reader
        
        with pytest.raises(ValueError, match="Start page.*cannot be greater"):
            read_pdf_pages("test.pdf", 5, 3)
    
    @patch('src.pdf_processor.PyPDF2.PdfReader')
    def test_read_pdf_pages_success(self, mock_pdf_reader):
        """Test successful PDF reading."""
        # Create mock pages with text
        mock_pages = []
        for i in range(5):
            page = Mock()
            page.extract_text.return_value = f"Page {i+1} content"
            mock_pages.append(page)
        
        mock_reader = Mock()
        mock_reader.pages = mock_pages
        mock_pdf_reader.return_value = mock_reader
        
        # Mock open file
        with patch('builtins.open', mock_open()):
            result = read_pdf_pages("test.pdf", 2, 4)
        
        # Should read pages 2-4
        assert "Page 2 content" in result
        assert "Page 3 content" in result
        assert "Page 4 content" in result
        assert "Page 1 content" not in result
        assert "Page 5 content" not in result
    
    def test_split_text_preserves_content(self):
        """Test that splitting and joining preserves original content."""
        original = "This is a test sentence. Another test sentence."
        chunks = split_text_into_chunks(original, chunk_size=20)
        reconstructed = " ".join(chunks)
        # The reconstructed text should contain all words from original
        for word in original.split():
            assert word in reconstructed