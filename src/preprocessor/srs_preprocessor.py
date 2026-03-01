"""
SRS Document Preprocessor
Handles automatic preprocessing of Software Requirement Specification documents.
"""

import re
from pathlib import Path
from typing import Dict, List
import docx
import PyPDF2
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class SRSPreprocessor:
    """Preprocesses SRS documents for UML diagram generation."""
    
    def __init__(self):
        """Initialize the SRS preprocessor."""
        self.supported_formats = ['.txt', '.pdf', '.docx', '.doc']
        
    def preprocess(self, file_path: str) -> Dict:
        """
        Preprocess an SRS document.
        
        Args:
            file_path: Path to the SRS document
            
        Returns:
            Dictionary containing preprocessed text and metadata
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"SRS file not found: {file_path}")
        
        # Extract text based on file format
        logger.info(f"Reading file: {file_path.name}")
        raw_text = self._extract_text(file_path)
        
        # Clean and normalize text
        logger.info("Cleaning and normalizing text...")
        cleaned_text = self._clean_text(raw_text)
        
        # Extract sections
        logger.info("Extracting sections...")
        sections = self._extract_sections(cleaned_text)
        
        # Tokenize and prepare for analysis
        logger.info("Tokenizing text...")
        tokens = self._tokenize(cleaned_text)
        
        return {
            'raw_text': raw_text,
            'cleaned_text': cleaned_text,
            'sections': sections,
            'tokens': tokens,
            'file_name': file_path.name,
            'file_path': str(file_path)
        }
    
    def _extract_text(self, file_path: Path) -> str:
        """Extract text from various file formats."""
        suffix = file_path.suffix.lower()
        
        if suffix == '.txt':
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        
        elif suffix == '.pdf':
            return self._extract_from_pdf(file_path)
        
        elif suffix in ['.docx', '.doc']:
            return self._extract_from_docx(file_path)
        
        else:
            raise ValueError(f"Unsupported file format: {suffix}")
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file."""
        text = []
        try:
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text.append(page.extract_text())
            return '\n'.join(text)
        except Exception as e:
            logger.warning(f"Error extracting PDF: {e}")
            return ""
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file."""
        try:
            doc = docx.Document(file_path)
            text = []
            for paragraph in doc.paragraphs:
                text.append(paragraph.text)
            return '\n'.join(text)
        except Exception as e:
            logger.warning(f"Error extracting DOCX: {e}")
            return ""
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important punctuation
        text = re.sub(r'[^\w\s.,;:()\-\[\]{}]', '', text)
        
        # Normalize line breaks
        text = re.sub(r'\n\s*\n', '\n\n', text)
        
        return text.strip()
    
    def _extract_sections(self, text: str) -> Dict[str, str]:
        """Extract different sections from the SRS document."""
        sections = {}
        
        # Common SRS section patterns
        section_patterns = {
            'introduction': r'(?i)(1\.?\s*introduction|introduction)',
            'functional_requirements': r'(?i)(functional\s*requirements?|3\.?\s*functional)',
            'non_functional_requirements': r'(?i)(non[-\s]?functional\s*requirements?)',
            'system_features': r'(?i)(system\s*features?|features?)',
            'use_cases': r'(?i)(use\s*cases?|scenarios?)',
            'actors': r'(?i)(actors?|users?|stakeholders?)',
            'constraints': r'(?i)(constraints?|limitations?)',
        }
        
        for section_name, pattern in section_patterns.items():
            matches = re.finditer(pattern, text)
            for match in matches:
                start = match.end()
                # Find next section or end of text
                end = len(text)
                for other_pattern in section_patterns.values():
                    next_match = re.search(other_pattern, text[start:])
                    if next_match:
                        end = min(end, start + next_match.start())
                sections[section_name] = text[start:end].strip()
                break
        
        return sections
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into words and sentences."""
        # Simple word tokenization
        words = re.findall(r'\b\w+\b', text.lower())
        return words
