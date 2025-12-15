"""
ELI5 (Explain Like I'm 5) analyzer module.
"""
import time
from typing import List, Tuple
from fireworks import Fireworks
from .pdf_processor import read_pdf_pages, split_text_into_chunks
from .progress_manager import save_progress, load_progress

def get_eli5_explanation(client: Fireworks, text_chunk: str) -> str:
    """Get ELI5 explanation from the model."""
    try:
        response = client.chat.completions.create(
            model="accounts/fireworks/models/deepseek-v3-0324",
            messages=[
                {"role": "user", "content": f"Explain the following passage like I'm 5 years old (ELI5):\n\n{text_chunk}"}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        if response.choices and response.choices[0].message:
            return response.choices[0].message.content
        else:
            return "No explanation generated."
            
    except Exception as e:
        print(f"Error getting explanation: {str(e)}")
        return f"Error getting explanation: {str(e)}"

def analyze_pdf_eli5(
    client: Fireworks,
    pdf_path: str,
    start_page: int = 23,
    end_page: int = 6275,
    chunk_size: int = 512,
    progress_file: str = "eli5_progress_backup.json",
    rate_limit_delay: int = 2
) -> Tuple[List[str], List[str]]:
    """
    Main ELI5 analysis function.
    
    Args:
        client: Fireworks client
        pdf_path: Path to PDF file
        start_page: Starting page number
        end_page: Ending page number
        chunk_size: Size of text chunks
        progress_file: File to save/load progress
        rate_limit_delay: Delay between API calls (in seconds)
    
    Returns:
        Tuple of (chunks, explanations)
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
    explanations = []
    loaded_chunks, loaded_explanations, loaded_total = load_progress(progress_file)
    
    if loaded_chunks and loaded_explanations:
        # Check if total chunks match
        if loaded_total == len(chunks):
            # Use loaded explanations
            explanations = loaded_explanations
            print(f"Resuming from chunk {len(explanations) + 1:,}/{len(chunks):,}")
        else:
            print(f"Warning: Total chunks in progress file ({loaded_total}) doesn't match current chunks ({len(chunks)}).")
            # Still try to use what we can
            if len(loaded_explanations) > 0:
                explanations = loaded_explanations
                print(f"Using {len(explanations)} existing explanations")
    
    # Get ELI5 explanations for each chunk (starting from where we left off)
    start_index = len(explanations)
    
    for i in range(start_index, len(chunks)):
        print(f"\nProcessing chunk {i+1:,}/{len(chunks):,}...")
        chunk = chunks[i]
        
        # Add delay to avoid rate limiting
        if i > start_index and (i - start_index) % 50 == 0:
            print(f"Pausing for {rate_limit_delay} seconds to avoid rate limiting...")
            time.sleep(rate_limit_delay)
        
        try:
            explanation = get_eli5_explanation(client, chunk)
            explanations.append(explanation)
            
            # Save progress every 10 chunks
            if (i + 1 - start_index) % 10 == 0:
                save_progress(chunks, explanations, progress_file, "chunk", "explanation")
                print(f"Progress saved. Processed {i+1} chunks so far.")
                print(f"Current explanation preview: {explanation[:150]}...")
                
        except Exception as e:
            print(f"Error processing chunk {i+1}: {str(e)}")
            # Save partial progress on error
            save_progress(chunks, explanations, progress_file, "chunk", "explanation")
            print(f"Partial progress saved after error.")
            # Continue with next chunk
            continue
    
    # Final save after completion
    save_progress(chunks, explanations, progress_file, "chunk", "explanation")
    print("Final progress saved.")
    
    return chunks, explanations