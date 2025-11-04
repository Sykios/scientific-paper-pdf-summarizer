"""
FastAPI backend for scientific paper PDF summarizer.
Provides endpoints for PDF upload, querying, and answer generation.
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
from datetime import datetime

from backend.pdf_processor import PDFProcessor
from backend.retriever import HybridRetriever
from backend.llm import OllamaLLM


app = FastAPI(
    title="Scientific Paper PDF Summarizer",
    description="Local RAG application for scientific PDFs",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
pdf_processor = PDFProcessor(chunk_size=1000, overlap=200)
retriever = HybridRetriever(persist_directory="./data/chroma_db")
llm = OllamaLLM(model="qwen2.5:7b")

# Storage for uploaded PDFs
UPLOAD_DIR = "./data/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Session storage for conversation history
conversation_history = []


class QueryRequest(BaseModel):
    """Request model for querying."""
    query: str
    top_k: int = 5


class QueryResponse(BaseModel):
    """Response model for query results."""
    answer: str
    sources: List[dict]
    timestamp: str


@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup."""
    retriever.create_collection()
    
    # Check if Ollama model is available
    if not llm.check_model_available():
        print(f"Warning: Model {llm.model} not available in Ollama. Please pull it first:")
        print(f"  ollama pull {llm.model}")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Scientific Paper PDF Summarizer API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/upload",
            "query": "/query",
            "documents": "/documents",
            "clear": "/clear",
            "health": "/health",
            "export": "/export"
        }
    }


@app.post("/upload")
async def upload_pdfs(files: List[UploadFile] = File(...)):
    """
    Upload PDF files for processing.
    
    Args:
        files: List of PDF files (1-10)
        
    Returns:
        Processing status and statistics
    """
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 PDFs allowed")
    
    if len(files) < 1:
        raise HTTPException(status_code=400, detail="At least 1 PDF required")
    
    processed_files = []
    total_chunks = 0
    
    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail=f"File {file.filename} is not a PDF"
            )
        
        # Save uploaded file
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process PDF
        title = file.filename.replace('.pdf', '')
        chunks = pdf_processor.process_pdf(file_path, title)
        
        # Add to retriever
        retriever.add_documents(chunks)
        
        processed_files.append({
            'filename': file.filename,
            'chunks': len(chunks),
            'title': title
        })
        total_chunks += len(chunks)
    
    return {
        'status': 'success',
        'files_processed': len(files),
        'total_chunks': total_chunks,
        'files': processed_files
    }


@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query documents and generate answer.
    
    Args:
        request: Query request with question and parameters
        
    Returns:
        Generated answer with sources
    """
    # Retrieve relevant chunks
    results = retriever.hybrid_retrieve(
        query=request.query,
        top_k=request.top_k
    )
    
    if not results:
        answer = "Kann ich nicht belegen. Keine relevanten Dokumente gefunden."
        sources = []
    else:
        # Generate answer using LLM
        answer = llm.generate_answer(
            query=request.query,
            context_chunks=results
        )
        
        # Format sources
        sources = [
            {
                'title': r['metadata']['title'],
                'page': r['metadata']['page_number'],
                'text_preview': r['text'][:200] + '...' if len(r['text']) > 200 else r['text'],
                'relevance_score': round(r['score'], 3)
            }
            for r in results
        ]
    
    # Add to conversation history
    timestamp = datetime.now().isoformat()
    conversation_entry = {
        'query': request.query,
        'answer': answer,
        'sources': sources,
        'timestamp': timestamp
    }
    conversation_history.append(conversation_entry)
    
    return QueryResponse(
        answer=answer,
        sources=sources,
        timestamp=timestamp
    )


@app.get("/documents")
async def list_documents():
    """List all uploaded documents."""
    files = []
    if os.path.exists(UPLOAD_DIR):
        for filename in os.listdir(UPLOAD_DIR):
            if filename.endswith('.pdf'):
                file_path = os.path.join(UPLOAD_DIR, filename)
                files.append({
                    'filename': filename,
                    'size': os.path.getsize(file_path),
                    'title': filename.replace('.pdf', '')
                })
    
    return {
        'documents': files,
        'count': len(files)
    }


@app.delete("/clear")
async def clear_documents():
    """Clear all documents and reset the system."""
    # Clear vector store
    retriever.clear_collection()
    retriever.create_collection()
    
    # Clear uploaded files
    if os.path.exists(UPLOAD_DIR):
        shutil.rmtree(UPLOAD_DIR)
        os.makedirs(UPLOAD_DIR)
    
    # Clear conversation history
    conversation_history.clear()
    
    return {'status': 'success', 'message': 'All documents cleared'}


@app.get("/export")
async def export_conversation():
    """
    Export conversation history as Markdown.
    
    Returns:
        Markdown formatted conversation log
    """
    if not conversation_history:
        return {
            'markdown': '# Conversation History\n\nNo conversations yet.',
            'count': 0
        }
    
    markdown = "# Scientific Paper PDF Summarizer - Conversation Log\n\n"
    markdown += f"Exported: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
    markdown += "---\n\n"
    
    for i, entry in enumerate(conversation_history, 1):
        markdown += f"## Query {i}\n\n"
        markdown += f"**Time:** {entry['timestamp']}\n\n"
        markdown += f"**Question:** {entry['query']}\n\n"
        markdown += f"**Answer:** {entry['answer']}\n\n"
        
        if entry['sources']:
            markdown += "**Sources:**\n\n"
            for j, source in enumerate(entry['sources'], 1):
                markdown += f"{j}. [{source['title']}, Seite {source['page']}] "
                markdown += f"(Relevance: {source['relevance_score']})\n"
                markdown += f"   > {source['text_preview']}\n\n"
        
        markdown += "---\n\n"
    
    return {
        'markdown': markdown,
        'count': len(conversation_history)
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    ollama_status = llm.check_model_available()
    
    return {
        'status': 'healthy',
        'ollama_available': ollama_status,
        'model': llm.model,
        'documents_count': len(retriever.documents) if retriever.documents else 0
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
