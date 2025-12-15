"""
Tests for literary analyzer module.
"""
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.literary_analyzer import get_formal_literary_analysis, analyze_pdf_literary

class TestLiteraryAnalyzer:
    """Test literary analyzer functionality."""
    
    @patch('src.literary_analyzer.Fireworks')
    def test_get_formal_literary_analysis_success(self, mock_fireworks):
        """Test successful literary analysis generation."""
        # Mock response
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "This is a formal literary analysis."
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        
        # Mock client
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_fireworks.return_value = mock_client
        
        result = get_formal_literary_analysis(mock_client, "Test passage")
        
        assert result == "This is a formal literary analysis."
        mock_client.chat.completions.create.assert_called_once()
        
        # Check system prompt
        call_args = mock_client.chat.completions.create.call_args
        messages = call_args[1]['messages']
        assert messages[0]['role'] == 'system'
        assert 'literature student' in messages[0]['content']
    
    @patch('src.literary_analyzer.Fireworks')
    def test_get_formal_literary_analysis_no_choices(self, mock_fireworks):
        """Test literary analysis with no choices in response."""
        mock_response = Mock()
        mock_response.choices = []
        
        mock_client = Mock()
        mock_client.chat.completions.create.return_value = mock_response
        mock_fireworks.return_value = mock_client
        
        result = get_formal_literary_analysis(mock_client, "Test passage")
        
        assert result == "No analysis generated."
    
    @patch('src.literary_analyzer.Fireworks')
    def test_get_formal_literary_analysis_api_error(self, mock_fireworks):
        """Test literary analysis with API error."""
        mock_client = Mock()
        mock_client.chat.completions.create.side_effect = Exception("API Error")
        mock_fireworks.return_value = mock_client
        
        result = get_formal_literary_analysis(mock_client, "Test passage")
        
        assert "Error getting analysis" in result
    
    @patch('src.literary_analyzer.read_pdf_pages')
    @patch('src.literary_analyzer.split_text_into_chunks')
    @patch('src.literary_analyzer.load_progress')
    @patch('src.literary_analyzer.save_progress')
    def test_analyze_pdf_literary_success(
        self, 
        mock_save_progress, 
        mock_load_progress, 
        mock_split_chunks, 
        mock_read_pdf
    ):
        """Test successful literary analysis."""
        # Mock dependencies
        mock_read_pdf.return_value = "Sample PDF text content" * 100
        mock_split_chunks.return_value = ["passage1", "passage2", "passage3"]
        mock_load_progress.return_value = (None, None, 0)  # No saved progress
        
        # Mock client
        mock_client = Mock()
        mock_response = Mock()
        mock_choice = Mock()
        mock_message = Mock()
        mock_message.content = "Formal literary analysis"
        mock_choice.message = mock_message
        mock_response.choices = [mock_choice]
        mock_client.chat.completions.create.return_value = mock_response
        
        # Mock time.sleep to speed up test
        with patch('src.literary_analyzer.time.sleep'):
            chunks, analyses = analyze_pdf_literary(
                client=mock_client,
                pdf_path="test.pdf",
                start_page=1,
                end_page=10,
                chunk_size=512,
                progress_file="test_progress.json",
                rate_limit_delay=0  # No delay for tests
            )
        
        assert len(chunks) == 3
        assert len(analyses) == 3
        assert all(analysis == "Formal literary analysis" for analysis in analyses)
        mock_save_progress.assert_called()
    
    @patch('src.literary_analyzer.read_pdf_pages')
    def test_analyze_pdf_literary_no_text(self, mock_read_pdf):
        """Test literary analysis with no text in PDF."""
        mock_read_pdf.return_value = ""
        
        mock_client = Mock()
        
        with pytest.raises(ValueError, match="No text found"):
            analyze_pdf_literary(
                client=mock_client,
                pdf_path="empty.pdf",
                start_page=1,
                end_page=10
            )
    
    def test_literary_system_prompt(self):
        """Test that literary analysis uses the correct system prompt."""
        with patch('src.literary_analyzer.Fireworks') as mock_fireworks:
            mock_client = Mock()
            mock_response = Mock()
            mock_choice = Mock()
            mock_message = Mock()
            mock_message.content = "Analysis"
            mock_choice.message = mock_message
            mock_response.choices = [mock_choice]
            mock_client.chat.completions.create.return_value = mock_response
            mock_fireworks.return_value = mock_client
            
            get_formal_literary_analysis(mock_client, "Test passage")
            
            # Verify system prompt
            call_args = mock_client.chat.completions.create.call_args
            messages = call_args[1]['messages']
            
            assert len(messages) == 2
            assert messages[0]['role'] == 'system'
            assert 'literature student' in messages[0]['content']
            assert 'professional literature analyst' in messages[0]['content']
            
            assert messages[1]['role'] == 'user'
            assert 'formal, scholarly analysis' in messages[1]['content']