"""
Tests for ELI5 analyzer module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.eli5_analyzer import get_eli5_explanation, analyze_pdf_eli5

class TestELI5Analyzer:
    """Test ELI5 analyzer functionality."""
    
    @patch('src.eli5_analyzer.Fireworks')
    def test_get_eli5_explanation_success(self, mock_fireworks):
        """Test successful ELI5 explanation generation."""
        # Mock response
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "This is an ELI5 explanation."
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        
        # Mock client
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_fireworks.return_value = mock_client
        
        result = get_eli5_explanation(mock_client, "Test text")
        
        assert result == "This is an ELI5 explanation."
        mock_client.chat.completions.create.assert_called_once()
    
    @patch('src.eli5_analyzer.Fireworks')
    def test_get_eli5_explanation_no_choices(self, mock_fireworks):
        """Test ELI5 explanation with no choices in response."""
        mock_response = Mock()
        mock_response.choices = []
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_fireworks.return_value = mock_client
        
        result = get_eli5_explanation(mock_client, "Test text")
        
        assert result == "No explanation generated."
    
    @patch('src.eli5_analyzer.Fireworks')
    def test_get_eli5_explanation_api_error(self, mock_fireworks):
        """Test ELI5 explanation with API error."""
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        mock_fireworks.return_value = mock_client
        
        result = get_eli5_explanation(mock_client, "Test text")
        
        assert "Error getting explanation" in result
    
    @patch('src.eli5_analyzer.read_pdf_pages')
    @patch('src.eli5_analyzer.split_text_into_chunks')
    @patch('src.eli5_analyzer.load_progress')
    @patch('src.eli5_analyzer.save_progress')
    def test_analyze_pdf_eli5_success(
        self, 
        mock_save_progress, 
        mock_load_progress, 
        mock_split_chunks, 
        mock_read_pdf
    ):
        """Test successful ELI5 analysis."""
        # Mock dependencies
        mock_read_pdf.return_value = "Sample PDF text content" * 100
        mock_split_chunks.return_value = ["chunk1", "chunk2", "chunk3"]
        mock_load_progress.return_value = (None, None, 0)  # No saved progress
        
        # Mock client
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "ELI5 explanation"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        
        # Mock time.sleep to speed up test
        with patch('src.eli5_analyzer.time.sleep'):
            chunks, explanations = analyze_pdf_eli5(
                client=mock_client,
                pdf_path="test.pdf",
                start_page=1,
                end_page=10,
                chunk_size=512,
                progress_file="test_progress.json",
                rate_limit_delay=0  # No delay for tests
            )
        
        assert len(chunks) == 3
        assert len(explanations) == 3
        assert all(exp == "ELI5 explanation" for exp in explanations)
        mock_save_progress.assert_called()
    
    @patch('src.eli5_analyzer.read_pdf_pages')
    def test_analyze_pdf_eli5_no_text(self, mock_read_pdf):
        """Test ELI5 analysis with no text in PDF."""
        mock_read_pdf.return_value = ""
        
        mock_client = Mock()
        
        with pytest.raises(ValueError, match="No text found"):
            analyze_pdf_eli5(
                client=mock_client,
                pdf_path="empty.pdf",
                start_page=1,
                end_page=10
            )
    
    @patch('src.eli5_analyzer.read_pdf_pages')
    @patch('src.eli5_analyzer.split_text_into_chunks')
    @patch('src.eli5_analyzer.load_progress')
    def test_analyze_pdf_eli5_resume_progress(
        self, 
        mock_load_progress, 
        mock_split_chunks, 
        mock_read_pdf
    ):
        """Test ELI5 analysis resuming from saved progress."""
        # Mock dependencies
        mock_read_pdf.return_value = "Sample PDF text content" * 100
        mock_split_chunks.return_value = ["chunk1", "chunk2", "chunk3"]
        
        # Simulate saved progress with 2 explanations already done
        mock_load_progress.return_value = (
            ["chunk1", "chunk2", "chunk3"],
            ["explanation1", "explanation2"],
            3
        )
        
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "New ELI5 explanation"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        
        with patch('src.eli5_analyzer.time.sleep'):
            with patch('src.eli5_analyzer.save_progress') as mock_save:
                chunks, explanations = analyze_pdf_eli5(
                    client=mock_client,
                    pdf_path="test.pdf",
                    start_page=1,
                    end_page=10
                )
        
        # Should only call API for the 3rd chunk (first 2 already done)
        assert mock_client.chat.completions.create.call_count == 1
        assert len(explanations) == 3