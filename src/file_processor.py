import os
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import hashlib
import mimetypes

# Document processing imports
import fitz  # PyMuPDF for PDFs
import docx  # python-docx for Word documents
import openpyxl  # for Excel files
import csv
import json
from PIL import Image
import pytesseract  # for OCR on images

from utils.helpers import get_file_hash, clean_text

logger = logging.getLogger(__name__)

class UniversalFileProcessor:
    """Universal file processor that can handle multiple file formats."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.saved_files_dir = self.data_dir / "uploaded_files"
        self.saved_files_dir.mkdir(parents=True, exist_ok=True)
        
        # Supported file types and their processors
        self.supported_types = {
            # Document formats
            '.pdf': self._process_pdf,
            '.docx': self._process_docx,
            '.doc': self._process_doc,
            '.txt': self._process_txt,
            '.md': self._process_markdown,
            '.rtf': self._process_rtf,
            
            # Spreadsheet formats
            '.xlsx': self._process_excel,
            '.xls': self._process_excel,
            '.csv': self._process_csv,
            
            # Presentation formats
            '.pptx': self._process_pptx,
            '.ppt': self._process_ppt,
            
            # Image formats (with OCR)
            '.png': self._process_image,
            '.jpg': self._process_image,
            '.jpeg': self._process_image,
            '.gif': self._process_image,
            '.bmp': self._process_image,
            '.tiff': self._process_image,
            
            # Data formats
            '.json': self._process_json,
            '.xml': self._process_xml,
            '.html': self._process_html,
            '.htm': self._process_html,
            
            # Code files
            '.py': self._process_code,
            '.js': self._process_code,
            '.java': self._process_code,
            '.cpp': self._process_code,
            '.c': self._process_code,
            '.cs': self._process_code,
            '.php': self._process_code,
            '.rb': self._process_code,
            '.go': self._process_code,
            '.rs': self._process_code,
        }
    
    def _decode_content(self, content: bytes) -> str:
        """Safely decode byte content with multiple encoding attempts."""
        if not isinstance(content, bytes):
            return str(content)
        
        # Try different encodings in order of preference
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                return content.decode(encoding)
            except UnicodeDecodeError:
                continue
        
        # If all encodings fail, use utf-8 with error handling
        return content.decode('utf-8', errors='ignore')
    
    def get_supported_extensions(self) -> List[str]:
        """Get list of all supported file extensions."""
        return list(self.supported_types.keys())
    
    def is_supported(self, file_path_or_name: str) -> bool:
        """Check if file type is supported."""
        extension = Path(file_path_or_name).suffix.lower()
        return extension in self.supported_types
    
    def extract_text_from_uploaded_file(self, uploaded_file) -> str:
        """Extract text from any supported uploaded file format."""
        try:
            file_extension = Path(uploaded_file.name).suffix.lower()
            
            if file_extension not in self.supported_types:
                logger.warning(f"Unsupported file type: {file_extension}")
                return f"File type {file_extension} is not supported for text extraction."
            
            # Get the appropriate processor
            processor = self.supported_types[file_extension]
            
            # Process the file
            text_content = processor(uploaded_file)
            
            return clean_text(text_content) if text_content else ""
            
        except Exception as e:
            logger.error(f"Error extracting text from {uploaded_file.name}: {str(e)}")
            return f"Error processing file: {str(e)}"
    
    def _process_pdf(self, uploaded_file) -> str:
        """Process PDF files."""
        file_content = uploaded_file.read()
        uploaded_file.seek(0)
        
        doc = fitz.open(stream=file_content, filetype="pdf")
        text_content = ""
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()
            text_content += f"\n\n--- Page {page_num + 1} ---\n\n{text}"
        
        doc.close()
        return text_content
    
    def _process_docx(self, uploaded_file) -> str:
        """Process DOCX files."""
        try:
            doc = docx.Document(uploaded_file)
            text_content = ""
            
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text_content += cell.text + " "
                    text_content += "\n"
            
            return text_content
        except Exception as e:
            logger.error(f"Error processing DOCX: {e}")
            return f"Error processing DOCX file: {str(e)}"
    
    def _process_doc(self, uploaded_file) -> str:
        """Process DOC files (legacy Word format)."""
        try:
            # For .doc files, we'll try to read as text or suggest conversion
            return "Legacy .doc format detected. Please convert to .docx for better text extraction."
        except Exception as e:
            return f"Error processing DOC file: {str(e)}"
    
    def _process_txt(self, uploaded_file) -> str:
        """Process plain text files."""
        try:
            content = uploaded_file.read()
            return self._decode_content(content)
        except Exception as e:
            return f"Error processing text file: {str(e)}"
    
    def _process_markdown(self, uploaded_file) -> str:
        """Process Markdown files."""
        return self._process_txt(uploaded_file)
    
    def _process_rtf(self, uploaded_file) -> str:
        """Process RTF files."""
        try:
            # Basic RTF processing - strip RTF formatting
            content = self._process_txt(uploaded_file)
            # Remove basic RTF tags (this is a simplified approach)
            import re
            content = re.sub(r'\\[a-z]+\d*\s?', '', content)
            content = re.sub(r'[{}]', '', content)
            return content
        except Exception as e:
            return f"Error processing RTF file: {str(e)}"
    
    def _process_excel(self, uploaded_file) -> str:
        """Process Excel files (.xlsx, .xls)."""
        try:
            workbook = openpyxl.load_workbook(uploaded_file)
            text_content = ""
            
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text_content += f"\n\n--- Sheet: {sheet_name} ---\n\n"
                
                for row in sheet.iter_rows(values_only=True):
                    row_text = [str(cell) if cell is not None else "" for cell in row]
                    text_content += "\t".join(row_text) + "\n"
            
            return text_content
        except Exception as e:
            return f"Error processing Excel file: {str(e)}"
    
    def _process_csv(self, uploaded_file) -> str:
        """Process CSV files."""
        try:
            content = uploaded_file.read()
            content = self._decode_content(content)
            
            # Parse CSV
            import io
            csv_reader = csv.reader(io.StringIO(content))
            text_content = ""
            
            for row in csv_reader:
                text_content += "\t".join(row) + "\n"
            
            return text_content
        except Exception as e:
            return f"Error processing CSV file: {str(e)}"
    
    def _process_pptx(self, uploaded_file) -> str:
        """Process PowerPoint files."""
        try:
            from pptx import Presentation
            prs = Presentation(uploaded_file)
            text_content = ""
            
            for slide_num, slide in enumerate(prs.slides, 1):
                text_content += f"\n\n--- Slide {slide_num} ---\n\n"
                
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text_content += shape.text + "\n"
            
            return text_content
        except Exception as e:
            return f"Error processing PowerPoint file: {str(e)}"
    
    def _process_ppt(self, uploaded_file) -> str:
        """Process legacy PowerPoint files."""
        return "Legacy .ppt format detected. Please convert to .pptx for better text extraction."
    
    def _process_image(self, uploaded_file) -> str:
        """Process image files using OCR."""
        try:
            image = Image.open(uploaded_file)
            # Use OCR to extract text from image
            text = pytesseract.image_to_string(image)
            return f"Text extracted from image using OCR:\n\n{text}"
        except Exception as e:
            return f"Error processing image file (OCR failed): {str(e)}"
    
    def _process_json(self, uploaded_file) -> str:
        """Process JSON files."""
        try:
            content = uploaded_file.read()
            content = self._decode_content(content)
            
            data = json.loads(content)
            # Convert JSON to readable text
            return json.dumps(data, indent=2)
        except Exception as e:
            return f"Error processing JSON file: {str(e)}"
    
    def _process_xml(self, uploaded_file) -> str:
        """Process XML files."""
        try:
            import xml.etree.ElementTree as ET
            content = uploaded_file.read()
            content = self._decode_content(content)
            
            root = ET.fromstring(content)
            
            def extract_text(element, level=0):
                text = ""
                indent = "  " * level
                if element.text and element.text.strip():
                    text += f"{indent}{element.tag}: {element.text.strip()}\n"
                else:
                    text += f"{indent}{element.tag}\n"
                
                for child in element:
                    text += extract_text(child, level + 1)
                
                return text
            
            return extract_text(root)
        except Exception as e:
            return f"Error processing XML file: {str(e)}"
    
    def _process_html(self, uploaded_file) -> str:
        """Process HTML files."""
        try:
            from bs4 import BeautifulSoup
            content = uploaded_file.read()
            content = self._decode_content(content)
            
            soup = BeautifulSoup(content, 'html.parser')
            # Extract text content, removing HTML tags
            return soup.get_text(separator='\n', strip=True)
        except Exception as e:
            # Fallback: basic HTML tag removal
            try:
                import re
                content = self._process_txt(uploaded_file)
                # Remove HTML tags
                clean_content = re.sub(r'<[^>]+>', '', content)
                return clean_content
            except:
                return f"Error processing HTML file: {str(e)}"
    
    def _process_code(self, uploaded_file) -> str:
        """Process code files."""
        try:
            content = self._process_txt(uploaded_file)
            file_extension = Path(uploaded_file.name).suffix.lower()
            return f"Code file ({file_extension}):\n\n{content}"
        except Exception as e:
            return f"Error processing code file: {str(e)}"
    
    def get_file_info(self, uploaded_file) -> Dict[str, Any]:
        """Get comprehensive file information."""
        try:
            file_extension = Path(uploaded_file.name).suffix.lower()
            file_size = uploaded_file.size if hasattr(uploaded_file, 'size') else len(uploaded_file.read())
            uploaded_file.seek(0)  # Reset file pointer
            
            # Get MIME type
            mime_type, _ = mimetypes.guess_type(uploaded_file.name)
            
            return {
                'name': uploaded_file.name,
                'extension': file_extension,
                'size': file_size,
                'size_mb': file_size / (1024 * 1024),
                'mime_type': mime_type,
                'is_supported': self.is_supported(uploaded_file.name),
                'processor_available': file_extension in self.supported_types
            }
        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return {
                'name': uploaded_file.name,
                'error': str(e)
            }
    
    def save_uploaded_file(self, uploaded_file, custom_id: str = None) -> Dict[str, Any]:
        """Save uploaded file with metadata."""
        try:
            # Generate file hash and safe filename
            file_content = uploaded_file.read()
            uploaded_file.seek(0)
            
            file_hash = hashlib.md5(file_content).hexdigest()
            file_extension = Path(uploaded_file.name).suffix.lower()
            
            if custom_id:
                safe_filename = f"{custom_id}_{file_hash[:8]}_{uploaded_file.name}"
            else:
                safe_filename = f"{file_hash[:8]}_{uploaded_file.name}"
            
            saved_path = self.saved_files_dir / safe_filename
            
            # Save the file
            with open(saved_path, 'wb') as f:
                f.write(file_content)
            
            # Get file info
            file_info = self.get_file_info(uploaded_file)
            file_info.update({
                'saved_path': str(saved_path),
                'saved_filename': safe_filename,
                'file_hash': file_hash,
                'custom_id': custom_id
            })
            
            logger.info(f"File saved: {safe_filename}")
            return file_info
            
        except Exception as e:
            logger.error(f"Error saving file {uploaded_file.name}: {str(e)}")
            raise