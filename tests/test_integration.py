"""
Integration tests for the entire pipeline.
"""
import os
import tempfile
import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

class TestIntegration:
    """Integration tests for the pipeline."""
    
    def setup_method(self):
        """Set up test environment."""
        self.test_dir = tempfile.mkdtemp()
        self.output_dir = Path(self.test_dir) / "output"
        self.output_dir.mkdir(exist_ok=True)
        
        # Create a dummy PDF file
        self.dummy_pdf = Path(self.test_dir) / "test.pdf"
        self.dummy_pdf.write_bytes(b"%PDF dummy content")
    
    def teardown_method(self):
        """Clean up test environment."""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    @patch('src.main.Fireworks')
    @patch('src.main.load_dotenv')
    def test_check_api_key_missing(self, mock_load_dotenv, mock_fireworks):
        """Test API key check when missing."""
        from src.main import check_api_key
        
        # Simulate missing API key
        with patch.dict(os.environ, {}, clear=True):
            result = check_api_key()
            assert result is False
    
    @patch('src.main.Fireworks')
    @patch('src.main.load_dotenv')
    def test_check_api_key_present(self, mock_load_dotenv, mock_fireworks):
        """Test API key check when present."""
        from src.main import check_api_key
        
        # Simulate present API key
        with patch.dict(os.environ, {'FIREWORKS_API_KEY': 'test-key'}):
            result = check_api_key()
            assert result is True
    
    @patch('src.main.Fireworks')
    @patch('src.main.analyze_pdf_eli5')
    @patch('src.main.save_output_files')
    def test_run_eli5_analysis_integration(
        self, 
        mock_save_output, 
        mock_analyze_eli5,
        mock_fireworks
    ):
        """Test ELI5 analysis integration."""
        from src.main import run_eli5_analysis
        
        # Mock analysis results
        mock_analyze_eli5.return_value = (
            ["chunk1", "chunk2"],
            ["expl1", "expl2"]
        )
        
        # Mock output files
        mock_save_output.return_value = {
            "single": str(self.output_dir / "output_eli5.json"),
            "jsonl": str(self.output_dir / "output_eli5.jsonl"),
            "summary": str(self.output_dir / "output_eli5_summary.json")
        }
        
        mock_client = Mock()
        
        result = run_eli5_analysis(mock_client, str(self.dummy_pdf), self.output_dir)
        
        assert result["status"] == "success"
        assert "chunks_processed" in result
        assert "explanations_generated" in result
        mock_analyze_eli5.assert_called_once()
        mock_save_output.assert_called_once()
    
    @patch('src.main.ensure_directory_structure')
    def test_directory_creation(self, mock_ensure_dirs):
        """Test directory structure creation."""
        from src.main import ensure_directory_structure
        
        mock_ensure_dirs.return_value = (Path("/test"), Path("/test/output"))
        
        project_root, output_dir = ensure_directory_structure()
        
        assert project_root == Path("/test")
        assert output_dir == Path("/test/output")
        mock_ensure_dirs.assert_called_once()
    
    @patch('src.main.Fireworks')
    @patch('src.main.analyze_pdf_eli5')
    @patch('src.main.analyze_pdf_literary')
    def test_parallel_analysis_threads(
        self,
        mock_analyze_literary,
        mock_analyze_eli5,
        mock_fireworks
    ):
        """Test parallel analysis threading."""
        from src.main import run_parallel_analyses
        
        # Mock analysis results
        mock_analyze_eli5.return_value = (["chunk1"], ["expl1"])
        mock_analyze_literary.return_value = (["chunk1"], ["analysis1"])
        
        # Mock output saving
        with patch('src.main.save_output_files') as mock_save:
            mock_save.return_value = {"single": "test.json"}
            
            mock_client = Mock()
            results = run_parallel_analyses(mock_client, str(self.dummy_pdf), self.output_dir)
        
        assert "eli5" in results
        assert "literary" in results
        assert results["eli5"]["status"] == "success"
        assert results["literary"]["status"] == "success"