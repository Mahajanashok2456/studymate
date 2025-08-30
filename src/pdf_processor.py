"""PDF processing module for extracting and chunking text from PDF documents."""

import logging
import fitz  # PyMuPDF
from pathlib import Path
from typing import List, Dict, Any, Optional
import streamlit as st
from src.utils.helpers import clean_text, chunk_text, get_file_hash
from src.utils.config import Config

logger = logging.getLogger(__name__)

class PDFProcessor:
    """Handles PDF text extraction and preprocessing."""
    
    def __init__(self):
        """Initialize PDF processor."""
        self.chunk_size = Config.PDF_CHUNK_SIZE
        self.chunk_overlap = Config.PDF_CHUNK_OVERLAP
        self.saved_pdfs_dir = Path(Config.NOTES_DIR) / "pdfs"
        self.saved_pdfs_dir.mkdir(parents=True, exist_ok=True)
    
    def extract_text(self, file_path: str) -> str:
        """Extract text from PDF file (wrapper method for compatibility).
        
        Args:
            file_path: Path to PDF file as string
            
        Returns:
            Extracted text content
        """
        return self.extract_text_from_pdf(Path(file_path))
        
    def extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text content
        """
        try:
            doc = fitz.open(file_path)
            text_content = ""
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                text_content += f"\n\n--- Page {page_num + 1} ---\n\n{text}"
            
            doc.close()
            return clean_text(text_content)
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {str(e)}")
            raise
    
    def extract_text_from_uploaded_file(self, uploaded_file) -> str:
        """Extract text from Streamlit uploaded file.
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            Extracted text content
        """
        try:
            # Read file content
            file_content = uploaded_file.read()
            
            # Create a temporary file-like object
            doc = fitz.open(stream=file_content, filetype="pdf")
            text_content = ""
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                text = page.get_text()
                text_content += f"\n\n--- Page {page_num + 1} ---\n\n{text}"
            
            doc.close()
            return clean_text(text_content)
            
        except Exception as e:
            logger.error(f"Error extracting text from uploaded file {uploaded_file.name}: {str(e)}")
            raise
    
    def extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract metadata from PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Dictionary containing metadata
        """
        try:
            doc = fitz.open(file_path)
            metadata = doc.metadata
            
            # Add additional info
            metadata.update({
                'page_count': len(doc),
                'file_size': file_path.stat().st_size,
                'file_name': file_path.name
            })
            
            doc.close()
            return metadata
            
        except Exception as e:
            logger.error(f"Error extracting metadata from PDF {file_path}: {str(e)}")
            return {}
    
    def extract_metadata_from_uploaded_file(self, uploaded_file) -> Dict[str, Any]:
        """Extract metadata from Streamlit uploaded file.
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            Dictionary containing metadata
        """
        try:
            file_content = uploaded_file.read()
            uploaded_file.seek(0)  # Reset file pointer
            
            doc = fitz.open(stream=file_content, filetype="pdf")
            metadata = doc.metadata
            
            # Add additional info
            metadata.update({
                'page_count': len(doc),
                'file_size': len(file_content),
                'file_name': uploaded_file.name,
                'file_hash': get_file_hash(file_content)
            })
            
            doc.close()
            return metadata
            
        except Exception as e:
            logger.error(f"Error extracting metadata from uploaded file {uploaded_file.name}: {str(e)}")
            return {}
    
    def chunk_text_content(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Split text into chunks with metadata.
        
        Args:
            text: Text content to chunk
            metadata: Optional metadata to include with chunks
            
        Returns:
            List of chunk dictionaries
        """
        chunks = chunk_text(text, self.chunk_size, self.chunk_overlap)
        
        chunk_list = []
        for i, chunk in enumerate(chunks):
            chunk_dict = {
                'content': chunk,
                'chunk_id': i,
                'chunk_size': len(chunk),
                'metadata': metadata or {}
            }
            chunk_list.append(chunk_dict)
        
        return chunk_list
    
    def extract_and_chunk(self, uploaded_file) -> List[Dict[str, Any]]:
        """Complete pipeline: extract text and create chunks.
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            List of text chunks with metadata
        """
        try:
            # Extract metadata
            metadata = self.extract_metadata_from_uploaded_file(uploaded_file)
            
            # Extract text
            text_content = self.extract_text_from_uploaded_file(uploaded_file)
            
            if not text_content.strip():
                logger.warning(f"No text content extracted from {uploaded_file.name}")
                return []
            
            # Create chunks
            chunks = self.chunk_text_content(text_content, metadata)
            
            logger.info(f"Successfully processed {uploaded_file.name}: {len(chunks)} chunks created")
            return chunks
            
        except Exception as e:
            logger.error(f"Error in extract_and_chunk for {uploaded_file.name}: {str(e)}")
            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
            return []
    
    def extract_images(self, file_path: Path, output_dir: Path) -> List[Path]:
        """Extract images from PDF file.
        
        Args:
            file_path: Path to PDF file
            output_dir: Directory to save extracted images
            
        Returns:
            List of paths to extracted images
        """
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            doc = fitz.open(file_path)
            image_paths = []
            
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                image_list = page.get_images()
                
                for img_index, img in enumerate(image_list):
                    xref = img[0]
                    pix = fitz.Pixmap(doc, xref)
                    
                    if pix.n - pix.alpha < 4:  # GRAY or RGB
                        img_name = f"page_{page_num + 1}_img_{img_index + 1}.png"
                        img_path = output_dir / img_name
                        pix.save(str(img_path))
                        image_paths.append(img_path)
                    
                    pix = None
            
            doc.close()
            return image_paths
            
        except Exception as e:
            logger.error(f"Error extracting images from PDF {file_path}: {str(e)}")
            return []
    
    def get_document_stats(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics about processed document.
        
        Args:
            chunks: List of text chunks
            
        Returns:
            Dictionary containing document statistics
        """
        if not chunks:
            return {}
        
        total_chars = sum(len(chunk['content']) for chunk in chunks)
        total_words = sum(len(chunk['content'].split()) for chunk in chunks)
        
        # Get metadata from first chunk
        metadata = chunks[0].get('metadata', {})
        
        stats = {
            'total_chunks': len(chunks),
            'total_characters': total_chars,
            'total_words': total_words,
            'average_chunk_size': total_chars / len(chunks) if chunks else 0,
            'file_name': metadata.get('file_name', 'Unknown'),
            'page_count': metadata.get('page_count', 0),
            'file_size_bytes': metadata.get('file_size', 0)
        }
        
        return stats
    
    def validate_pdf(self, uploaded_file) -> bool:
        """Validate if uploaded file is a valid PDF.
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            True if valid PDF, False otherwise
        """
        try:
            file_content = uploaded_file.read()
            uploaded_file.seek(0)  # Reset file pointer
            
            # Try to open with PyMuPDF
            doc = fitz.open(stream=file_content, filetype="pdf")
            doc.close()
            return True
            
        except Exception as e:
            logger.error(f"Invalid PDF file {uploaded_file.name}: {str(e)}")
            return False
    
    def save_pdf_for_future_retrieval(self, uploaded_file, note_id: str) -> Dict[str, Any]:
        """Save uploaded PDF file for future retrieval and reference.
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            note_id: ID of the associated note
            
        Returns:
            Dictionary containing saved file information
        """
        try:
            # Generate unique filename
            file_hash = get_file_hash(uploaded_file.getvalue())
            safe_filename = f"{note_id}_{file_hash[:8]}_{uploaded_file.name}"
            saved_path = self.saved_pdfs_dir / safe_filename
            
            # Save the PDF file
            with open(saved_path, 'wb') as f:
                f.write(uploaded_file.getvalue())
            
            # Extract metadata
            metadata = self.extract_metadata_from_uploaded_file(uploaded_file)
            
            file_info = {
                'original_name': uploaded_file.name,
                'saved_path': str(saved_path),
                'saved_filename': safe_filename,
                'file_hash': file_hash,
                'file_size': uploaded_file.size,
                'note_id': note_id,
                'metadata': metadata
            }
            
            logger.info(f"PDF saved for future retrieval: {safe_filename}")
            return file_info
            
        except Exception as e:
            logger.error(f"Error saving PDF {uploaded_file.name}: {str(e)}")
            raise
    
    def get_saved_pdf_path(self, note_id: str, original_filename: str) -> Optional[Path]:
        """Get the path to a saved PDF file.
        
        Args:
            note_id: ID of the associated note
            original_filename: Original filename of the PDF
            
        Returns:
            Path to saved PDF file if found, None otherwise
        """
        try:
            # Search for files matching the pattern
            pattern = f"{note_id}_*_{original_filename}"
            matching_files = list(self.saved_pdfs_dir.glob(pattern))
            
            if matching_files:
                return matching_files[0]
            return None
            
        except Exception as e:
            logger.error(f"Error finding saved PDF for note {note_id}: {str(e)}")
            return None
    
    def list_saved_pdfs(self) -> List[Dict[str, Any]]:
        """List all saved PDF files.
        
        Returns:
            List of dictionaries containing PDF file information
        """
        try:
            pdf_files = []
            
            for pdf_path in self.saved_pdfs_dir.glob("*.pdf"):
                # Parse filename to extract info
                filename_parts = pdf_path.stem.split('_', 2)
                if len(filename_parts) >= 3:
                    note_id = filename_parts[0]
                    file_hash = filename_parts[1]
                    original_name = filename_parts[2] + '.pdf'
                else:
                    note_id = "unknown"
                    file_hash = "unknown"
                    original_name = pdf_path.name
                
                file_info = {
                    'note_id': note_id,
                    'original_name': original_name,
                    'saved_path': str(pdf_path),
                    'saved_filename': pdf_path.name,
                    'file_hash': file_hash,
                    'file_size': pdf_path.stat().st_size,
                    'created_date': pdf_path.stat().st_ctime
                }
                
                pdf_files.append(file_info)
            
            return sorted(pdf_files, key=lambda x: x['created_date'], reverse=True)
            
        except Exception as e:
            logger.error(f"Error listing saved PDFs: {str(e)}")
            return []
    
    def save_pdf_with_metadata(self, uploaded_file, pdf_id: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Save uploaded PDF file with custom metadata for organization.
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            pdf_id: Unique ID for this PDF
            metadata: Dictionary containing PDF metadata
            
        Returns:
            Dictionary containing saved file information
        """
        try:
            # Generate safe filename
            file_hash = get_file_hash(uploaded_file.getvalue())
            safe_filename = f"{pdf_id}_{file_hash[:8]}_{uploaded_file.name}"
            saved_path = self.saved_pdfs_dir / safe_filename
            
            # Save the PDF file
            with open(saved_path, 'wb') as f:
                f.write(uploaded_file.getvalue())
            
            # Create comprehensive file info
            file_info = {
                'pdf_id': pdf_id,
                'original_name': uploaded_file.name,
                'saved_path': str(saved_path),
                'saved_filename': safe_filename,
                'file_hash': file_hash,
                'file_size': uploaded_file.size,
                'metadata': metadata
            }
            
            # Save metadata to a JSON file for easy retrieval
            import json
            metadata_path = self.saved_pdfs_dir / f"{pdf_id}_metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(file_info, f, indent=2)
            
            logger.info(f"PDF saved with metadata: {safe_filename}")
            return file_info
            
        except Exception as e:
            logger.error(f"Error saving PDF with metadata {uploaded_file.name}: {str(e)}")
            raise
    
    def delete_saved_pdf(self, note_id: str, original_filename: str) -> bool:
        """Delete a saved PDF file.
        
        Args:
            note_id: ID of the associated note
            original_filename: Original filename of the PDF
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            pdf_path = self.get_saved_pdf_path(note_id, original_filename)
            if pdf_path and pdf_path.exists():
                pdf_path.unlink()
                logger.info(f"Deleted saved PDF: {pdf_path.name}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error deleting saved PDF for note {note_id}: {str(e)}")
            return False
    
    def get_pdf_storage_stats(self) -> Dict[str, Any]:
        """Get statistics about PDF storage.
        
        Returns:
            Dictionary containing storage statistics
        """
        try:
            saved_pdfs = self.list_saved_pdfs()
            total_size = sum(pdf['file_size'] for pdf in saved_pdfs)
            
            stats = {
                'total_pdfs': len(saved_pdfs),
                'total_size_bytes': total_size,
                'total_size_mb': total_size / (1024 * 1024),
                'storage_directory': str(self.saved_pdfs_dir),
                'recent_pdfs': saved_pdfs[:5]  # Most recent 5
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting PDF storage stats: {str(e)}")
            return {}