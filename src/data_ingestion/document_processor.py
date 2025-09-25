"""Document processing utilities for 3GPP specifications."""

import re
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional
import PyPDF2
from docx import Document
import openpyxl
from loguru import logger

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from models import DocumentChunk
from config import settings


class DocumentProcessor:
    """Processes various document formats and extracts text content."""
    
    def __init__(self):
        self.supported_formats = {'.pdf', '.docx', '.doc', '.xlsx', '.xls', '.txt'}
    
    def extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file."""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {e}")
            return ""
    
    def extract_text_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file."""
        try:
            # Check if file exists and is readable
            if not file_path.exists():
                logger.error(f"File does not exist: {file_path}")
                return ""
            
            # Try to open the document
            doc = Document(str(file_path))
            text = ""
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text += cell.text + " "
                    text += "\n"
            
            return text.strip()
        except Exception as e:
            logger.error(f"Error extracting text from DOCX {file_path}: {e}")
            return ""
    
    def extract_text_from_excel(self, file_path: Path) -> str:
        """Extract text from Excel file."""
        try:
            workbook = openpyxl.load_workbook(file_path)
            text = ""
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                for row in sheet.iter_rows():
                    row_text = " ".join([str(cell.value) for cell in row if cell.value])
                    if row_text.strip():
                        text += row_text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error extracting text from Excel {file_path}: {e}")
            return ""
    
    def extract_text_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Error reading TXT file {file_path}: {e}")
            return ""
    
    def extract_text(self, file_path: Path) -> str:
        """Extract text from supported document formats."""
        suffix = file_path.suffix.lower()
        
        if suffix == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif suffix in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path)
        elif suffix in ['.xlsx', '.xls']:
            return self.extract_text_from_excel(file_path)
        elif suffix == '.txt':
            return self.extract_text_from_txt(file_path)
        else:
            logger.warning(f"Unsupported file format: {suffix}")
            return ""
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize extracted text."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove page numbers and headers/footers
        text = re.sub(r'^\s*\d+\s*$', '', text, flags=re.MULTILINE)
        
        # Remove table of contents patterns
        text = re.sub(r'^\s*\d+\.\d+.*?\.{3,}\s*\d+\s*$', '', text, flags=re.MULTILINE)
        
        # Remove common 3GPP document artifacts
        text = re.sub(r'3GPP TS \d+\.\d+ V\d+\.\d+\.\d+.*?Page \d+ of \d+', '', text)
        
        return text.strip()
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks."""
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings within the last 100 characters
                sentence_end = text.rfind('.', end - 100, end)
                if sentence_end > start + chunk_size // 2:
                    end = sentence_end + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - overlap
        
        return chunks
    
    def extract_metadata(self, file_path: Path, content: str) -> Dict[str, Any]:
        """Extract metadata from document."""
        metadata = {
            'filename': file_path.name,
            'file_size': file_path.stat().st_size,
            'file_type': file_path.suffix.lower(),
            'content_length': len(content),
            'chunk_count': len(self.chunk_text(content))
        }
        
        # Extract 3GPP document information
        gpp_match = re.search(r'3GPP\s+TS\s+(\d+\.\d+)', content, re.IGNORECASE)
        if gpp_match:
            metadata['3gpp_ts_number'] = gpp_match.group(1)
        
        # Extract version information
        version_match = re.search(r'V(\d+\.\d+\.\d+)', content)
        if version_match:
            metadata['version'] = version_match.group(1)
        
        # Extract release information
        release_match = re.search(r'Release\s+(\d+)', content, re.IGNORECASE)
        if release_match:
            metadata['release'] = release_match.group(1)
        
        return metadata
    
    def process_document(self, file_path: Path) -> List[DocumentChunk]:
        """Process a document and return chunks."""
        logger.info(f"Processing document: {file_path}")
        
        # Extract text
        raw_text = self.extract_text(file_path)
        if not raw_text:
            logger.warning(f"No text extracted from {file_path}")
            return []
        
        # Clean text
        cleaned_text = self.clean_text(raw_text)
        
        # Extract metadata
        metadata = self.extract_metadata(file_path, cleaned_text)
        
        # Generate document ID
        doc_id = hashlib.md5(str(file_path).encode()).hexdigest()
        
        # Chunk text
        text_chunks = self.chunk_text(cleaned_text)
        
        # Create document chunks
        chunks = []
        for i, chunk_text in enumerate(text_chunks):
            chunk_id = f"{doc_id}_{i}"
            chunk = DocumentChunk(
                chunk_id=chunk_id,
                document_id=doc_id,
                content=chunk_text,
                metadata={**metadata, 'chunk_index': i},
                source_reference=f"{file_path.name} (chunk {i+1})"
            )
            chunks.append(chunk)
        
        logger.info(f"Created {len(chunks)} chunks from {file_path}")
        return chunks
