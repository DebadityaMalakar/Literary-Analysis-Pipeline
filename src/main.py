"""
Main controller for literary analysis pipeline.
"""
import os
import sys
import time
import threading
import json
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv
from fireworks import Fireworks

# Import our modules
from .pdf_processor import read_pdf_pages, split_text_into_chunks
from .eli5_analyzer import analyze_pdf_eli5, get_eli5_explanation
from .literary_analyzer import analyze_pdf_literary, get_formal_literary_analysis
from .data_formatter import save_output_files, get_conversation_count
from .progress_manager import load_progress, save_progress, cleanup_progress_file

def check_api_key() -> bool:
    """Check if Fireworks API key is set."""
    api_key = os.getenv("FIREWORKS_API_KEY")
    if not api_key:
        print("❌ FIREWORKS_API_KEY environment variable is not set!")
        print("Please set it using one of these methods:")
        print("1. Export in terminal: export FIREWORKS_API_KEY='your-key-here'")
        print("2. Create a .env file in the project root with: FIREWORKS_API_KEY='your-key-here'")
        print("3. Set it in your shell profile")
        return False
    return True

def ensure_directory_structure() -> tuple[Path, Path]:
    """Create necessary directories if they don't exist."""
    project_root = Path(__file__).parent.parent
    output_dir = project_root / "output"
    config_dir = project_root / "config"
    
    output_dir.mkdir(exist_ok=True)
    config_dir.mkdir(exist_ok=True)
    
    return project_root, output_dir

def run_eli5_analysis(client: Fireworks, pdf_path: str, output_dir: Path) -> Dict[str, Any]:
    """Run ELI5 analysis and save results."""
    print(f"\n{'='*60}")
    print("Starting ELI5 Analysis")
    print(f"{'='*60}")
    
    try:
        # Run analysis
        chunks, explanations = analyze_pdf_eli5(
            client=client,
            pdf_path=pdf_path,
            start_page=23,
            end_page=6275,
            chunk_size=512,
            progress_file="eli5_progress_backup.json",
            rate_limit_delay=2
        )
        
        # Save output files
        output_files = save_output_files(
            chunks=chunks,
            responses=explanations,
            output_dir=str(output_dir),
            base_filename="output_eli5",
            analysis_type="eli5"
        )
        
        print("\n✅ ELI5 analysis completed successfully!")
        return {
            "status": "success",
            "chunks_processed": len(chunks),
            "explanations_generated": len(explanations),
            "output_files": output_files,
            "main_output": str(output_dir / "output_eli5.json")
        }
        
    except Exception as e:
        print(f"❌ Error in ELI5 analysis: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }

def run_literary_analysis(client: Fireworks, pdf_path: str, output_dir: Path) -> Dict[str, Any]:
    """Run literary analysis and save results."""
    print(f"\n{'='*60}")
    print("Starting Literary Analysis")
    print(f"{'='*60}")
    
    try:
        # Run analysis
        chunks, analyses = analyze_pdf_literary(
            client=client,
            pdf_path=pdf_path,
            start_page=23,
            end_page=6275,
            chunk_size=512,
            progress_file="literary_analysis_progress_backup.json",
            rate_limit_delay=2
        )
        
        # Save output files
        output_files = save_output_files(
            chunks=chunks,
            responses=analyses,
            output_dir=str(output_dir),
            base_filename="output_analyst",
            analysis_type="literary"
        )
        
        print("\n✅ Literary analysis completed successfully!")
        return {
            "status": "success",
            "chunks_processed": len(chunks),
            "analyses_generated": len(analyses),
            "output_files": output_files,
            "main_output": str(output_dir / "output_analyst.json")
        }
        
    except Exception as e:
        print(f"❌ Error in literary analysis: {str(e)}")
        return {
            "status": "error",
            "message": str(e)
        }

def run_parallel_analyses(client: Fireworks, pdf_path: str, output_dir: Path) -> Dict[str, Any]:
    """
    Run both analyses in parallel with staggered start to avoid API rate limiting.
    """
    print(f"\n{'='*60}")
    print("Starting Parallel Analyses")
    print(f"{'='*60}")
    print("Running both ELI5 and Literary Analysis in parallel...")
    print("Starting with staggered delays to avoid API rate limiting.")
    
    results = {
        "eli5": {"status": "pending"},
        "literary": {"status": "pending"}
    }
    
    # Use threading with shared client
    def run_eli5():
        print("\n[ELI5 Thread] Starting ELI5 analysis...")
        results["eli5"] = run_eli5_analysis(client, pdf_path, output_dir)
    
    def run_literary():
        print("\n[Literary Thread] Starting literary analysis...")
        results["literary"] = run_literary_analysis(client, pdf_path, output_dir)
    
    # Create and start threads with staggered start
    eli5_thread = threading.Thread(target=run_eli5)
    literary_thread = threading.Thread(target=run_literary)
    
    # Start ELI5 first
    eli5_thread.start()
    time.sleep(2)  # Wait 2 seconds before starting literary analysis
    
    # Start literary analysis
    literary_thread.start()
    
    # Wait for both threads to complete
    eli5_thread.join()
    literary_thread.join()
    
    return results

def cleanup_temp_files():
    """Clean up temporary files created during analysis."""
    temp_files = [
        "eli5_progress_backup.json",
        "literary_analysis_progress_backup.json"
    ]
    
    cleaned = []
    for file in temp_files:
        if os.path.exists(file):
            try:
                os.remove(file)
                cleaned.append(file)
            except Exception as e:
                print(f"Warning: Could not remove {file}: {str(e)}")
    
    if cleaned:
        print(f"\nCleaned up temporary progress files: {', '.join(cleaned)}")

def display_results_summary(results: Dict[str, Any], analysis_type: str, output_dir: Path):
    """Display a summary of the analysis results."""
    print(f"\n{'='*60}")
    print("ANALYSIS RESULTS SUMMARY")
    print(f"{'='*60}")
    
    if results["status"] == "success":
        print(f"✅ {analysis_type.upper()} ANALYSIS SUCCESSFUL")
        print(f"\nStatistics:")
        print(f"  • Chunks processed: {results.get('chunks_processed', 0):,}")
        
        if analysis_type == "eli5":
            print(f"  • Explanations generated: {results.get('explanations_generated', 0):,}")
        else:
            print(f"  • Analyses generated: {results.get('analyses_generated', 0):,}")
        
        print(f"\nOutput files:")
        main_output = results.get("main_output", "")
        if main_output and os.path.exists(main_output):
            file_size = os.path.getsize(main_output)
            print(f"  • Main output: {main_output}")
            print(f"    Size: {file_size:,} bytes ({file_size/1024/1024:.2f} MB)")
            
            # Show number of conversations
            try:
                with open(main_output, 'r') as f:
                    data = json.load(f)
                    num_pairs = get_conversation_count(data)
                    print(f"    Conversation pairs: {num_pairs:,}")
            except:
                pass
        
        # List other output files
        output_files = results.get("output_files", {})
        for key, file_path in output_files.items():
            if key != "single" and os.path.exists(file_path):  # Skip main output
                print(f"  • {key}: {file_path}")
    
    else:
        print(f"❌ {analysis_type.upper()} ANALYSIS FAILED")
        print(f"Error: {results.get('message', 'Unknown error')}")

def main():
    """Main function to run the analysis pipeline."""
    print(f"\n{'='*60}")
    print("LITERARY ANALYSIS PIPELINE")
    print(f"{'='*60}")
    
    # Load environment variables
    load_dotenv()
    
    # Check API key first
    if not check_api_key():
        sys.exit(1)
    
    # Ensure directory structure exists
    project_root, output_dir = ensure_directory_structure()
    
    # Initialize Fireworks client
    client = Fireworks()
    
    # Get PDF file path
    print("\nPlease provide the PDF file to analyze:")
    pdf_path = input("PDF file path: ").strip()
    
    # Validate PDF file exists
    if not os.path.exists(pdf_path):
        print(f"❌ Error: PDF file not found at '{pdf_path}'")
        sys.exit(1)
    
    # Select analysis mode
    print(f"\n{'='*60}")
    print("SELECT ANALYSIS MODE")
    print(f"{'='*60}")
    print("1. ELI5 Analysis Only (Explain Like I'm 5)")
    print("2. Literary Analysis Only (Formal scholarly analysis)")
    print("3. Both Analyses (Run in parallel with staggered start)")
    print("4. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            # ELI5 only
            results = run_eli5_analysis(client, pdf_path, output_dir)
            display_results_summary(results, "eli5", output_dir)
            break
            
        elif choice == '2':
            # Literary only
            results = run_literary_analysis(client, pdf_path, output_dir)
            display_results_summary(results, "literary", output_dir)
            break
            
        elif choice == '3':
            # Both in parallel
            results = run_parallel_analyses(client, pdf_path, output_dir)
            
            # Display summary for both
            print(f"\n{'='*60}")
            print("PARALLEL ANALYSIS SUMMARY")
            print(f"{'='*60}")
            
            eli5_success = results["eli5"]["status"] == "success"
            literary_success = results["literary"]["status"] == "success"
            
            print(f"ELI5 Analysis: {'✅ SUCCESS' if eli5_success else '❌ FAILED'}")
            print(f"Literary Analysis: {'✅ SUCCESS' if literary_success else '❌ FAILED'}")
            
            if eli5_success:
                print(f"\nELI5 Output: {output_dir / 'output_eli5.json'}")
            if literary_success:
                print(f"Literary Output: {output_dir / 'output_analyst.json'}")
            
            break
            
        elif choice == '4':
            print("Exiting...")
            sys.exit(0)
        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")
    
    # Clean up temporary files
    cleanup_temp_files()
    
    print(f"\n{'='*60}")
    print("PIPELINE COMPLETE")
    print(f"{'='*60}")
    print(f"Project root: {project_root}")
    print(f"Output directory: {output_dir}")
    print(f"\nCheck the output directory for your analysis files.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user. Cleaning up...")
        cleanup_temp_files()
        print("Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        cleanup_temp_files()
        sys.exit(1)