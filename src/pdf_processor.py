"""
Shared PDF processing functionality.
"""
import os
from typing import List
import PyPDF2

def read_pdf_pages(file_path: str, start_page: int, end_page: int) -> str:
    """
    Read text from a range of pages in a PDF file.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found: {file_path}")
    
    all_text = []
    with open(file_path, 'rb') as file:
        pdf_reader = PyPDF2.PdfReader(file)
        
        # Validate page range
        total_pages = len(pdf_reader.pages)
        if start_page < 1 or start_page > total_pages:
            raise ValueError(f"Start page {start_page} is invalid. PDF has {total_pages} pages.")
        
        if end_page > total_pages:
            print(f"Warning: End page {end_page} exceeds total pages ({total_pages}). Using {total_pages} as end page.")
            end_page = total_pages
        
        if start_page > end_page:
            raise ValueError(f"Start page ({start_page}) cannot be greater than end page ({end_page}).")
        
        print(f"Reading pages {start_page} to {end_page}...")
        
        # Read text from specified page range
        for page_num in range(start_page - 1, end_page):  # Convert to 0-based index
            if (page_num - (start_page - 2)) % 50 == 0:  # Progress indicator every 50 pages
                print(f"  Processing page {page_num + 1}...")
            
            page = pdf_reader.pages[page_num]
            text = page.extract_text()
            if text.strip():  # Only add if there's actual text
                all_text.append(text)
    
    return ' '.join(all_text)

def split_text_into_chunks(text: str, chunk_size: int = 512) -> List[str]:
    """Split text into chunks of specified size."""
    chunks = []
    
    if not text.strip():
        return chunks
    
    # Clean up text - remove excessive whitespace but preserve paragraph structure
    text = text.replace('\n', ' ').replace('\r', ' ')
    text = ' '.join(text.split())  # Remove multiple spaces
    
    # Split into chunks, trying to break at sentence boundaries when possible
    start = 0
    while start < len(text):
        # Get the chunk
        end = start + chunk_size
        
        # If we're not at the end of the text, try to find a good break point
        if end < len(text):
            # Try to break at a period followed by space
            break_point = text.rfind('. ', start, end)
            if break_point != -1:
                end = break_point + 1  # Include the period
            # If no period, try to break at a space
            elif text[end] != ' ' and text.rfind(' ', start, end) != -1:
                end = text.rfind(' ', start, end)
        
        chunk = text[start:end].strip()
        if chunk:  # Only add non-empty chunks
            chunks.append(chunk)
        
        start = end
    
    return chunks