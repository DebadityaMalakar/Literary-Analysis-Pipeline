"""
Tests for data formatter module.
"""
import os
import json
import tempfile
import pytest
from src.data_formatter import (
    create_sharegpt_format,
    create_sharegpt_entries,
    create_traditional_format,
    save_output_files,
    get_conversation_count
)

class TestDataFormatter:
    """Test data formatter functionality."""
    
    def setup_method(self):
        """Set up test environment."""
        self.test_dir = tempfile.mkdtemp()
        self.chunks = ["First chunk", "Second chunk", "Third chunk"]
        self.responses = ["First response", "Second response", "Third response"]
    
    def teardown_method(self):
        """Clean up test environment."""
        if os.path.exists(self.test_dir):
            for file in os.listdir(self.test_dir):
                os.remove(os.path.join(self.test_dir, file))
            os.rmdir(self.test_dir)
    
    def test_create_sharegpt_format(self):
        """Test creating ShareGPT format."""
        result = create_sharegpt_format(self.chunks, self.responses)
        
        assert "conversations" in result
        assert len(result["conversations"]) == 6  # 3 pairs * 2 messages
        
        # Check structure
        for i in range(0, len(result["conversations"]), 2):
            assert result["conversations"][i]["from"] == "human"
            assert result["conversations"][i + 1]["from"] == "gpt"
    
    def test_create_sharegpt_format_with_prefixes(self):
        """Test creating ShareGPT format with prefixes."""
        result = create_sharegpt_format(
            self.chunks, 
            self.responses,
            human_prefix="Human: ",
            gpt_prefix="GPT: "
        )
        
        # Check prefixes are added
        assert result["conversations"][0]["value"].startswith("Human: ")
        assert result["conversations"][1]["value"].startswith("GPT: ")
    
    def test_create_sharegpt_format_mismatched_length(self):
        """Test with mismatched chunk and response counts."""
        chunks = ["chunk1", "chunk2"]
        responses = ["resp1"]
        
        result = create_sharegpt_format(chunks, responses)
        
        # Should create only 1 conversation pair
        assert len(result["conversations"]) == 2
    
    def test_create_sharegpt_entries(self):
        """Test creating ShareGPT entries."""
        entries = create_sharegpt_entries(self.chunks, self.responses)
        
        assert len(entries) == 3
        for entry in entries:
            assert "conversations" in entry
            assert len(entry["conversations"]) == 2
            assert entry["conversations"][0]["from"] == "human"
            assert entry["conversations"][1]["from"] == "gpt"
    
    def test_create_traditional_format(self):
        """Test creating traditional chat format."""
        entries = create_traditional_format(self.chunks, self.responses)
        
        assert len(entries) == 3
        for entry in entries:
            assert "messages" in entry
            assert len(entry["messages"]) == 2
            assert entry["messages"][0]["role"] == "user"
            assert entry["messages"][1]["role"] == "assistant"
    
    def test_save_output_files_eli5(self):
        """Test saving output files for ELI5 analysis."""
        output_files = save_output_files(
            chunks=self.chunks,
            responses=self.responses,
            output_dir=self.test_dir,
            base_filename="test_eli5",
            analysis_type="eli5"
        )
        
        # Check all files were created
        expected_files = ["single", "jsonl", "array", "traditional", "summary"]
        for key in expected_files:
            assert key in output_files
            assert os.path.exists(output_files[key])
        
        # Check main JSON file content
        with open(output_files["single"], 'r') as f:
            data = json.load(f)
            assert "conversations" in data
            assert len(data["conversations"]) == 6
    
    def test_save_output_files_literary(self):
        """Test saving output files for literary analysis."""
        output_files = save_output_files(
            chunks=self.chunks,
            responses=self.responses,
            output_dir=self.test_dir,
            base_filename="test_literary",
            analysis_type="literary"
        )
        
        # Check all files were created
        assert os.path.exists(output_files["single"])
        
        # Check that literary prefix is added
        with open(output_files["single"], 'r') as f:
            data = json.load(f)
            assert data["conversations"][0]["value"].startswith(
                "As a literature analyst"
            )
    
    def test_get_conversation_count(self):
        """Test getting conversation count from ShareGPT data."""
        test_data = {
            "conversations": [
                {"from": "human", "value": "test1"},
                {"from": "gpt", "value": "resp1"},
                {"from": "human", "value": "test2"},
                {"from": "gpt", "value": "resp2"}
            ]
        }
        
        count = get_conversation_count(test_data)
        assert count == 2
    
    def test_get_conversation_count_empty(self):
        """Test getting conversation count from empty data."""
        test_data = {}
        count = get_conversation_count(test_data)
        assert count == 0
    
    def test_save_output_files_empty(self):
        """Test saving empty data."""
        output_files = save_output_files(
            chunks=[],
            responses=[],
            output_dir=self.test_dir,
            base_filename="test_empty",
            analysis_type="eli5"
        )
        
        # Files should still be created
        assert os.path.exists(output_files["single"])
        
        with open(output_files["single"], 'r') as f:
            data = json.load(f)
            assert "conversations" in data
            assert len(data["conversations"]) == 0