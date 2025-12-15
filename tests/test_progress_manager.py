"""
Tests for progress manager module.
"""
import os
import json
import tempfile
import pytest
import shutil
import sys
from unittest.mock import patch
from src.progress_manager import save_progress, load_progress, cleanup_progress_file

class TestProgressManager:
    """Test progress manager functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.test_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.test_dir, "test_progress.json")
    
    def teardown_method(self):
        """Clean up test environment."""
        if os.path.exists(self.test_dir):
            # Use shutil.rmtree with ignore_errors for Windows compatibility
            shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_save_progress_success(self):
        """Test successful progress saving."""
        chunks = ["chunk1", "chunk2", "chunk3"]
        responses = ["resp1", "resp2"]
        
        result = save_progress(chunks, responses, self.test_file, "chunk", "response")
        
        assert result is True
        assert os.path.exists(self.test_file)
        
        # Verify file content
        with open(self.test_file, 'r') as f:
            data = json.load(f)
        
        assert data["responses_processed"] == 2
        assert data["total_chunks"] == 3
        assert len(data["data"]) == 3
    
    def test_save_progress_empty(self):
        """Test saving empty progress."""
        result = save_progress([], [], self.test_file)
        assert result is True
        assert os.path.exists(self.test_file)
    
    def test_save_progress_file_error(self):
        """Test progress saving with file error."""
        # Simulate file error without actually creating a directory
        with patch('builtins.open', side_effect=PermissionError("Permission denied")):
            result = save_progress(["test"], ["resp"], self.test_file)
            assert result is False
    
    def test_load_progress_nonexistent(self):
        """Test loading non-existent progress file."""
        chunks, responses, total = load_progress("nonexistent.json")
        assert chunks is None
        assert responses is None
        assert total == 0
    
    def test_load_progress_success(self):
        """Test successful progress loading."""
        # Create test data
        test_data = {
            "timestamp": 1234567890,
            "responses_processed": 2,
            "total_chunks": 3,
            "data": [
                {"index": 0, "chunk": "chunk1", "response": "resp1"},
                {"index": 1, "chunk": "chunk2", "response": "resp2"},
                {"index": 2, "chunk": "chunk3", "response": None}
            ]
        }
        
        with open(self.test_file, 'w') as f:
            json.dump(test_data, f)
        
        chunks, responses, total = load_progress(self.test_file)
        
        assert chunks == ["chunk1", "chunk2", "chunk3"]
        assert responses == ["resp1", "resp2"]
        assert total == 3
    
    def test_load_progress_with_different_keys(self):
        """Test loading progress with different key names."""
        test_data = {
            "timestamp": 1234567890,
            "responses_processed": 1,
            "total_chunks": 1,
            "data": [
                {"index": 0, "passage": "test passage", "analysis": "test analysis"}
            ]
        }
        
        with open(self.test_file, 'w') as f:
            json.dump(test_data, f)
        
        chunks, responses, total = load_progress(self.test_file)
        
        assert chunks == ["test passage"]
        assert responses == ["test analysis"]
        assert total == 1
    
    def test_load_progress_corrupted(self):
        """Test loading corrupted progress file."""
        with open(self.test_file, 'w') as f:
            f.write("invalid json content")
        
        chunks, responses, total = load_progress(self.test_file)
        
        # Should handle error gracefully
        assert chunks is None
        assert responses is None
        assert total == 0
    
    def test_cleanup_progress_file_exists(self):
        """Test cleanup when file exists."""
        # Create a test file
        with open(self.test_file, 'w') as f:
            f.write("test content")
        
        assert os.path.exists(self.test_file)
        result = cleanup_progress_file(self.test_file)
        assert result is True
        assert not os.path.exists(self.test_file)
    
    def test_cleanup_progress_file_not_exists(self):
        """Test cleanup when file doesn't exist."""
        result = cleanup_progress_file("nonexistent.json")
        assert result is True  # Should return True if file doesn't exist