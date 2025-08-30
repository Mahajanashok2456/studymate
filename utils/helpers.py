"""Helper utilities for StudyMate application."""

import logging
import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any
import streamlit as st

def setup_logging(log_level: str = "INFO") -> None:
    """Setup logging configuration."""
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('studymate.log'),
            logging.StreamHandler()
        ]
    )

def get_file_hash(file_content: bytes) -> str:
    """Generate MD5 hash for file content."""
    return hashlib.md5(file_content).hexdigest()

def save_uploaded_file(uploaded_file, upload_dir: Path) -> Path:
    """Save uploaded file to specified directory."""
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / uploaded_file.name
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path

def clean_text(text: str) -> str:
    """Clean and normalize text content."""
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove special characters but keep basic punctuation
    import re
    text = re.sub(r'[^\w\s.,!?;:()-]', '', text)
    
    return text.strip()

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """Split text into overlapping chunks."""
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings
            for i in range(end, max(start + chunk_size // 2, end - 100), -1):
                if text[i] in '.!?':
                    end = i + 1
                    break
        
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        
        start = end - overlap
        if start >= len(text):
            break
    
    return chunks

def format_response(response: str) -> str:
    """Format AI response for better readability."""
    # Add proper spacing
    response = response.replace('. ', '.\n\n')
    response = response.replace('? ', '?\n\n')
    response = response.replace('! ', '!\n\n')
    
    return response.strip()

def validate_file_type(file, allowed_types: List[str]) -> bool:
    """Validate uploaded file type. If allowed_types is empty, all files are accepted."""
    # If no restrictions (empty list), accept all files
    if not allowed_types:
        return True
    
    if hasattr(file, 'type'):
        return file.type in allowed_types
    elif hasattr(file, 'name'):
        extension = Path(file.name).suffix.lower()
        return extension in [f'.{t.split("/")[-1]}' for t in allowed_types]
    return False

def create_progress_bar(current: int, total: int, description: str = "") -> None:
    """Create a progress bar in Streamlit."""
    progress = current / total if total > 0 else 0
    st.progress(progress, text=f"{description} ({current}/{total})")

def safe_filename(filename: str) -> str:
    """Create a safe filename by removing/replacing invalid characters."""
    import re
    # Remove or replace invalid characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    
    return filename

def get_file_size_mb(file_path: Path) -> float:
    """Get file size in megabytes."""
    return file_path.stat().st_size / (1024 * 1024)

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + "..."

def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """Extract keywords from text using simple frequency analysis."""
    import re
    from collections import Counter
    
    # Simple keyword extraction
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    
    # Common stop words to filter out
    stop_words = {
        'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
        'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
        'after', 'above', 'below', 'between', 'among', 'this', 'that', 'these',
        'those', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have',
        'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
        'may', 'might', 'must', 'can', 'shall'
    }
    
    # Filter out stop words and get most common
    filtered_words = [word for word in words if word not in stop_words]
    word_counts = Counter(filtered_words)
    
    return [word for word, count in word_counts.most_common(max_keywords)]