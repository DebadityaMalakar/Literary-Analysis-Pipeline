"""
Progress saving and loading utilities.
"""
import json
import os
import time
from typing import List, Tuple, Optional, Any, Dict

def save_progress(
    chunks: List[str], 
    responses: List[str], 
    filename: str,
    chunk_key: str = "chunk", 
    response_key: str = "response"
) -> bool:
    """Save progress to a file."""
    try:
        progress_data: Dict[str, Any] = {
            "timestamp": time.time(),
            "responses_processed": len(responses),
            "total_chunks": len(chunks),
            "data": []
        }
        
        # Save as many pairs as we have
        min_length = min(len(chunks), len(responses))
        for i in range(min_length):
            entry = {
                "index": i,
                chunk_key: chunks[i],
                response_key: responses[i]
            }
            progress_data["data"].append(entry)
        
        # If we have extra chunks or responses, save what we can
        if len(chunks) > len(responses):
            for i in range(len(responses), len(chunks)):
                entry = {
                    "index": i,
                    chunk_key: chunks[i],
                    response_key: None
                }
                progress_data["data"].append(entry)
        elif len(responses) > len(chunks):
            for i in range(len(chunks), len(responses)):
                entry = {
                    "index": i,
                    chunk_key: None,
                    response_key: responses[i]
                }
                progress_data["data"].append(entry)
        
        with open(filename, 'w') as f:
            json.dump(progress_data, f, indent=2)
        
        print(f"Progress saved to {filename}")
        return True
        
    except Exception as e:
        print(f"Error saving progress: {str(e)}")
        return False

def load_progress(filename: str) -> Tuple[Optional[List[str]], Optional[List[str]], int]:
    """Load progress from a backup file."""
    if not os.path.exists(filename):
        return None, None, 0
    
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        
        # Extract chunks and responses
        chunks = []
        responses = []
        
        for item in data["data"]:
            # Find chunk and response keys dynamically
            chunk_keys = ["chunk", "passage", "text"]
            response_keys = ["explanation", "analysis", "response"]
            
            # Try to find chunk
            chunk_found = False
            for key in chunk_keys:
                if key in item and item[key] is not None:
                    chunks.append(item[key])
                    chunk_found = True
                    break
            
            if not chunk_found:
                chunks.append(None)
            
            # Try to find response
            response_found = False
            for key in response_keys:
                if key in item and item[key] is not None:
                    responses.append(item[key])
                    response_found = True
                    break
            
            if not response_found:
                responses.append(None)
        
        # Filter out None values
        chunks = [c for c in chunks if c is not None]
        responses = [r for r in responses if r is not None]
        
        print(f"Loaded progress: {len(responses)} responses for {len(chunks)} chunks")
        return chunks, responses, data.get("total_chunks", 0)
        
    except Exception as e:
        print(f"Error loading progress: {str(e)}")
        return None, None, 0

def cleanup_progress_file(filename: str) -> bool:
    """Remove progress file if it exists."""
    if os.path.exists(filename):
        try:
            os.remove(filename)
            print(f"Cleaned up progress file: {filename}")
            return True
        except Exception as e:
            print(f"Error cleaning up {filename}: {str(e)}")
            return False
    return True