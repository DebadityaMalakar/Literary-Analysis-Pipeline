"""
Formal literary analyzer module.
"""
import time
from typing import List, Tuple
from fireworks import Fireworks
from .pdf_processor import read_pdf_pages, split_text_into_chunks
from .progress_manager import save_progress, load_progress

def get_formal_literary_analysis(client: Fireworks, text_chunk: str) -> str:
    """Get formal literary analysis explanation from the model as a student would present to a literature analyst."""
    try:
        response = client.chat.completions.create(
            model="accounts/fireworks/models/deepseek-v3-0324",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a literature student presenting your final project analysis to a professional literature analyst. Your explanations should be formal, scholarly, and demonstrate deep understanding of literary techniques, themes, and contexts."
                },
                {
                    "role": "user", 
                    "content": f"As a literature student presenting to a professional literature analyst, provide a formal, scholarly analysis of this passage. Discuss literary devices, themes, historical context, and critical interpretations:\n\n{text_chunk}"
                }
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        if response.choices and response.choices[0].message:
            return response.choices[0].message.content
        else:
            return "No analysis generated."
            
    except Exception as e:
        print(f"Error getting analysis: {str(e)}")
        return f"Error getting analysis: {str(e)}"

def analyze_pdf_literary(
    client: Fireworks,
    pdf_path: str,
    start_page: int = 23,
    end_page: int = 6275,
    chunk_size: int = 512,
    progress_file: str = "literary_analysis_progress_backup.json",
    rate_limit_delay: int = 2
) -> Tuple[List[str], List[str]]:
    """
    Main literary analysis function.
    
    Args:
        client: Fireworks client
        pdf_path: Path to PDF file
        start_page: Starting page number
        end_page: Ending page number
        chunk_size: Size of text chunks
        progress_file: File to save/load progress
        rate_limit_delay: Delay between API calls (in seconds)
    
    Returns:
        Tuple of (chunks, analyses)
    """
    print(f"Reading pages {start_page} to {end_page} from PDF...")
    
    # Read text from page range
    all_text = read_pdf_pages(pdf_path, start_page, end_page)
    
    if not all_text.strip():
        raise ValueError(f"No text found in pages {start_page} to {end_page}.")
    
    print(f"Total text length: {len(all_text):,} characters")
    
    # Split text into chunks
    chunks = split_text_into_chunks(all_text, chunk_size=chunk_size)
    print(f"Number of {chunk_size}-character chunks: {len(chunks):,}")
    
    # Check for existing progress
    analyses = []
    loaded_chunks, loaded_analyses, loaded_total = load_progress(progress_file)
    
    if loaded_chunks and loaded_analyses:
        # Check if total chunks match
        if loaded_total == len(chunks):
            # Use loaded analyses
            analyses = loaded_analyses
            print(f"Resuming from chunk {len(analyses) + 1:,}/{len(chunks):,}")
        else:
            print(f"Warning: Total chunks in progress file ({loaded_total}) doesn't match current chunks ({len(chunks)}).")
            # Still try to use what we can
            if len(loaded_analyses) > 0:
                analyses = loaded_analyses
                print(f"Using {len(analyses)} existing analyses")
    
    # Get formal literary analyses for each chunk (starting from where we left off)
    start_index = len(analyses)
    
    for i in range(start_index, len(chunks)):
        print(f"\nAnalyzing chunk {i+1:,}/{len(chunks):,}...")
        chunk = chunks[i]
        
        # Add delay to avoid rate limiting
        if i > start_index and (i - start_index) % 50 == 0:
            print(f"Pausing for {rate_limit_delay} seconds to avoid rate limiting...")
            time.sleep(rate_limit_delay)
        
        try:
            analysis = get_formal_literary_analysis(client, chunk)
            analyses.append(analysis)
            
            # Save progress every 10 chunks
            if (i + 1 - start_index) % 10 == 0:
                save_progress(chunks, analyses, progress_file, "passage", "analysis")
                print(f"Progress saved. Processed {i+1} chunks so far.")
                print(f"Current analysis preview: {analysis[:150]}...")
                
        except Exception as e:
            print(f"Error analyzing chunk {i+1}: {str(e)}")
            # Save partial progress on error
            save_progress(chunks, analyses, progress_file, "passage", "analysis")
            print(f"Partial progress saved after error.")
            # Continue with next chunk
            continue
    
    # Final save after completion
    save_progress(chunks, analyses, progress_file, "passage", "analysis")
    print("Final progress saved.")
    
    return chunks, analyses