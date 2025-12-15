"""
Pytest configuration and fixtures.
"""
import os
import tempfile
import pytest
from pathlib import Path

@pytest.fixture
def temp_dir():
    """Create a temporary directory for tests."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)

@pytest.fixture
def sample_text():
    """Provide sample text for testing."""
    return """
    This is a sample text for testing the PDF processor.
    It contains multiple sentences. Each sentence should be properly handled.
    The text chunking should break this into appropriate pieces.
    Testing is important for software quality.
    """

@pytest.fixture
def mock_pdf_file(temp_dir):
    """Create a mock PDF file for testing."""
    pdf_path = temp_dir / "test.pdf"
    # Create a simple PDF-like file (not actual PDF, but enough for file existence tests)
    pdf_path.write_text("%PDF-1.4\n%Test PDF\n")
    return pdf_path

@pytest.fixture
def mock_fireworks_client():
    """Create a mock Fireworks client."""
    from unittest.mock import Mock
    
    client = Mock()
    
    # Mock the chat completions response structure
    mock_response = Mock()
    mock_choice = Mock()
    mock_message = Mock()
    mock_message.content = "Mocked AI response"
    mock_choice.message = mock_message
    mock_response.choices = [mock_choice]
    
    client.chat.completions.create.return_value = mock_response
    
    return client

@pytest.fixture
def progress_data():
    """Provide sample progress data for testing."""
    return {
        "timestamp": 1234567890,
        "responses_processed": 2,
        "total_chunks": 3,
        "data": [
            {"index": 0, "chunk": "chunk1", "response": "response1"},
            {"index": 1, "chunk": "chunk2", "response": "response2"},
            {"index": 2, "chunk": "chunk3", "response": None}
        ]
    }

@pytest.fixture
def env_with_api_key(monkeypatch):
    """Set up environment with API key."""
    monkeypatch.setenv('FIREWORKS_API_KEY', 'test-api-key-12345')
    return 'test-api-key-12345'

@pytest.fixture
def output_directory(temp_dir):
    """Create an output directory for tests."""
    output_dir = temp_dir / "output"
    output_dir.mkdir(exist_ok=True)
    return output_dir