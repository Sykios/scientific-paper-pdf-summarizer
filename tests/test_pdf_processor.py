"""
Tests for PDF processor module.
"""
import pytest
import os
from backend.pdf_processor import PDFProcessor


def test_pdf_processor_initialization():
    """Test PDF processor initialization."""
    processor = PDFProcessor(chunk_size=1000, overlap=200)
    assert processor.chunk_size == 1000
    assert processor.overlap == 200


def test_estimate_tokens():
    """Test token estimation."""
    processor = PDFProcessor()
    
    # Test with known text
    text = "This is a test sentence with approximately ten words here."
    tokens = processor.estimate_tokens(text)
    
    # Should be roughly len(text) / 4
    assert tokens > 0
    assert tokens == len(text) // 4


def test_chunk_text():
    """Test text chunking."""
    processor = PDFProcessor(chunk_size=50, overlap=10)
    
    text = "This is sentence one. This is sentence two. This is sentence three. " * 5
    chunks = processor.chunk_text(text, page_number=1)
    
    assert len(chunks) > 0
    assert all('text' in chunk for chunk in chunks)
    assert all('page_number' in chunk for chunk in chunks)
    assert all(chunk['page_number'] == 1 for chunk in chunks)


def test_chunk_text_empty():
    """Test chunking with empty text."""
    processor = PDFProcessor()
    chunks = processor.chunk_text("", page_number=1)
    
    # Should handle empty text gracefully
    assert isinstance(chunks, list)
