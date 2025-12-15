"""
Data formatting utilities for different output formats.
"""
import json
import time
import os
from typing import List, Dict, Any, Tuple

def create_sharegpt_format(
    chunks: List[str], 
    responses: List[str], 
    human_prefix: str = "", 
    gpt_prefix: str = ""
) -> Dict[str, Any]:
    """Create ShareGPT format JSON with conversations."""
    conversations = []
    
    # Check if we have matching pairs
    if len(chunks) != len(responses):
        print(f"Warning: Number of chunks ({len(chunks)}) and responses ({len(responses)}) don't match")
        print(f"Creating conversations for the {min(len(chunks), len(responses))} matching pairs...")
    
    # Create conversations for all matching pairs
    min_length = min(len(chunks), len(responses))
    for i in range(min_length):
        if chunks[i] and responses[i]:  # Only add if both exist
            # Human message
            human_message = f"{human_prefix}{chunks[i]}" if human_prefix else chunks[i]
            conversations.append({
                "from": "human",
                "value": human_message
            })
            # Assistant message
            gpt_message = f"{gpt_prefix}{responses[i]}" if gpt_prefix else responses[i]
            conversations.append({
                "from": "gpt",
                "value": gpt_message
            })
    
    # Wrap in ShareGPT format
    return {
        "conversations": conversations
    }

def create_sharegpt_entries(
    chunks: List[str], 
    responses: List[str],
    human_prefix: str = "", 
    gpt_prefix: str = ""
) -> List[Dict[str, Any]]:
    """Create multiple ShareGPT format entries (one per conversation pair)."""
    entries = []
    
    if len(chunks) != len(responses):
        print(f"Warning: Number of chunks ({len(chunks)}) and responses ({len(responses)}) don't match")
        print(f"Creating entries for the {min(len(chunks), len(responses))} matching pairs...")
    
    # Create one entry per conversation pair
    min_length = min(len(chunks), len(responses))
    for i in range(min_length):
        if chunks[i] and responses[i]:  # Only add if both exist
            human_message = f"{human_prefix}{chunks[i]}" if human_prefix else chunks[i]
            gpt_message = f"{gpt_prefix}{responses[i]}" if gpt_prefix else responses[i]
            
            entry = {
                "conversations": [
                    {
                        "from": "human",
                        "value": human_message
                    },
                    {
                        "from": "gpt",
                        "value": gpt_message
                    }
                ]
            }
            entries.append(entry)
    
    return entries

def create_traditional_format(chunks: List[str], responses: List[str]) -> List[Dict[str, Any]]:
    """Create traditional chat format for backward compatibility."""
    entries = []
    min_length = min(len(chunks), len(responses))
    
    for i in range(min_length):
        if chunks[i] and responses[i]:
            entry = {
                "messages": [
                    {"role": "user", "content": chunks[i]},
                    {"role": "assistant", "content": responses[i]}
                ]
            }
            entries.append(entry)
    
    return entries

def save_output_files(
    chunks: List[str], 
    responses: List[str], 
    output_dir: str,
    base_filename: str, 
    analysis_type: str = "analysis"
) -> Dict[str, str]:
    """
    Save analysis results in multiple formats.
    
    Returns:
        Dictionary mapping format names to file paths
    """
    # Prepare prefixes based on analysis type
    if analysis_type == "eli5":
        human_prefix = ""
        gpt_prefix = ""
        description = "ELI5 explanations"
    else:  # literary
        human_prefix = "As a literature analyst reviewing a student's final project, I request your formal scholarly analysis of this passage:\n\n"
        gpt_prefix = ""
        description = "Formal literary analysis"
    
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    output_files = {}
    
    # 1. Single ShareGPT format file
    sharegpt_data = create_sharegpt_format(chunks, responses, human_prefix, gpt_prefix)
    single_file = os.path.join(output_dir, f"{base_filename}.json")
    with open(single_file, 'w') as f:
        json.dump(sharegpt_data, f, indent=2)
    output_files["single"] = single_file
    
    # 2. JSONL format (one entry per line)
    sharegpt_entries = create_sharegpt_entries(chunks, responses, human_prefix, gpt_prefix)
    jsonl_file = os.path.join(output_dir, f"{base_filename}.jsonl")
    with open(jsonl_file, 'w') as f:
        for entry in sharegpt_entries:
            json_line = json.dumps(entry)
            f.write(json_line + "\n")
    output_files["jsonl"] = jsonl_file
    
    # 3. Array format
    array_file = os.path.join(output_dir, f"{base_filename}_array.json")
    with open(array_file, 'w') as f:
        json.dump(sharegpt_entries, f, indent=2)
    output_files["array"] = array_file
    
    # 4. Traditional format
    traditional_entries = create_traditional_format(chunks, responses)
    traditional_file = os.path.join(output_dir, f"{base_filename}_traditional.jsonl")
    with open(traditional_file, 'w') as f:
        for entry in traditional_entries:
            json_line = json.dumps(entry)
            f.write(json_line + "\n")
    output_files["traditional"] = traditional_file
    
    # 5. Summary statistics
    stats_data = {
        "project_name": f"{description.capitalize()} Project",
        "total_chunks_analyzed": len(responses),
        "total_chunks_available": len(chunks),
        "date_generated": time.strftime("%Y-%m-%d %H:%M:%S"),
        "analysis_type": analysis_type,
        "output_files": list(output_files.values())
    }
    
    stats_file = os.path.join(output_dir, f"{base_filename}_summary.json")
    with open(stats_file, 'w') as f:
        json.dump(stats_data, f, indent=2)
    output_files["summary"] = stats_file
    
    return output_files

def get_conversation_count(sharegpt_data: Dict[str, Any]) -> int:
    """Get the number of conversation pairs from ShareGPT data."""
    if "conversations" not in sharegpt_data:
        return 0
    return len(sharegpt_data["conversations"]) // 2