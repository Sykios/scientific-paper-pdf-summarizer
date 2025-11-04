"""
PDF processing and chunking module.
Handles PDF text extraction and chunking with ~1k tokens and 200 token overlap.
"""
import fitz  # PyMuPDF
from typing import List, Dict, Tuple
import re


class PDFProcessor:
    """Process PDFs and extract text with metadata."""
    
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        """
        Initialize PDF processor.
        
        Args:
            chunk_size: Target size for text chunks in tokens (approximate)
            overlap: Number of tokens to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def extract_text_from_pdf(self, pdf_path: str) -> List[Dict[str, any]]:
        """
        Extract text from PDF with page numbers.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of dictionaries containing text and metadata
        """
        doc = fitz.open(pdf_path)
        pages = []
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            pages.append({
                'page_number': page_num + 1,
                'text': text
            })
        
        doc.close()
        return pages
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate number of tokens in text.
        Simple approximation: ~4 characters per token.
        
        Args:
            text: Text to estimate tokens for
            
        Returns:
            Estimated number of tokens
        """
        # Simple approximation: average word length + space = ~5 chars per token
        return len(text) // 4
    
    def chunk_text(self, text: str, page_number: int) -> List[Dict[str, any]]:
        """
        Split text into chunks with overlap.
        
        Args:
            text: Text to chunk
            page_number: Page number for metadata
            
        Returns:
            List of text chunks with metadata
        """
        # Split into sentences to avoid breaking mid-sentence
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_size = 0
        
        for sentence in sentences:
            sentence_tokens = self.estimate_tokens(sentence)
            
            if current_size + sentence_tokens > self.chunk_size and current_chunk:
                # Save current chunk
                chunk_text = ' '.join(current_chunk)
                chunks.append({
                    'text': chunk_text,
                    'page_number': page_number,
                    'token_count': self.estimate_tokens(chunk_text)
                })
                
                # Start new chunk with overlap
                overlap_text = chunk_text[-self.overlap * 4:]  # Approximate overlap in characters
                overlap_sentences = re.split(r'(?<=[.!?])\s+', overlap_text)
                current_chunk = [s for s in overlap_sentences if s.strip()]
                current_size = sum(self.estimate_tokens(s) for s in current_chunk)
            
            current_chunk.append(sentence)
            current_size += sentence_tokens
        
        # Add final chunk
        if current_chunk:
            chunk_text = ' '.join(current_chunk)
            chunks.append({
                'text': chunk_text,
                'page_number': page_number,
                'token_count': self.estimate_tokens(chunk_text)
            })
        
        return chunks
    
    def process_pdf(self, pdf_path: str, title: str) -> List[Dict[str, any]]:
        """
        Process a PDF file into chunks with metadata.
        
        Args:
            pdf_path: Path to the PDF file
            title: Title of the document
            
        Returns:
            List of chunks with metadata
        """
        pages = self.extract_text_from_pdf(pdf_path)
        all_chunks = []
        
        for page_data in pages:
            if page_data['text'].strip():
                chunks = self.chunk_text(page_data['text'], page_data['page_number'])
                for chunk in chunks:
                    chunk['title'] = title
                    chunk['pdf_path'] = pdf_path
                all_chunks.extend(chunks)
        
        return all_chunks
